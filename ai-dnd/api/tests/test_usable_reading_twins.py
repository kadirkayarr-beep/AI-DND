"""Usable-reading twins of save-failure, replay, receipt and Undo tests (D-410 b, K12).

Flag on, most of these tests run the engine over a fake model with no front reading for
the line. The reading is swallowed and the old chain answers (the path
``front_reading.UnscriptedReadingError`` names). That path is real, but local play with
a working model does not take it.

Each test below runs again here, unchanged, with the reading answering usable
(``unclear``) next to the classifier fields the test's own fake scripts, so the reading
is the classifier's answer (no ``intent`` call of its own, see
``front_reading.with_reading``). A fake that refuses the reading gets the plain
``unclear`` one. A reading that fails, comes back invalid, or never happens fails the
twin.
"""
from __future__ import annotations

import importlib
import json
import os
from typing import TYPE_CHECKING, Any, cast
from unittest.mock import patch

import front_proposal
from api.ollama_adapter import AuthenticatedOllamaAdapter
from api.tests import front_reading
from api.tests import test_campaign_api as campaign_api
from api.tests import test_stage10b_model_boundary as boundary
from api.tests.front_reading import RouteWatch, call_kind, front_reply

if TYPE_CHECKING:
    import unittest
    from collections.abc import Callable, Mapping

# module -> class -> the tests that get a twin (a flag-on scan found a failed reading in
# a save, replay, receipt, rollback or Undo test)
TWINS: dict[str, dict[str, tuple[str, ...]]] = {
    "api.tests.test_action_economy_end_turn": {
        "EndTurnNarrationApiTests": (
            "test_end_turn_response_and_saved_receipt_keep_ordered_narration",
        ),
    },
    "api.tests.test_adventure_release": {
        "AdventureReleaseTests": (
            "test_failed_save_rolls_back_the_reward_and_retry_pays_once",
        ),
    },
    "api.tests.test_ambient_actions": {
        "AmbientActionsTests": (
            "test_a_click_without_effect_keeps_the_last_turns_undo",
            "test_a_refused_click_keeps_the_last_turns_undo",
            "test_a_replayed_click_promotes_once",
            "test_the_story_marks_an_undone_click_like_an_undone_turn",
            "test_undo_after_a_click_restores_the_scene_whole",
        ),
    },
    "api.tests.test_api": {
        "ApiContractTests": (
            "test_engine_exception_becomes_safe_error_and_rolls_back",
        ),
    },
    "api.tests.test_bound_speech_label": {
        "BoundSpeechLabelTests": (
            "test_http_label_history_save_replay",
        ),
    },
    "api.tests.test_campaign_api": {
        "CampaignApiTests": (
            "test_altered_exit_retry_conflicts_before_stale_campaign_check",
            "test_city_observation_and_discovery_receipts_survive_resume",
            "test_discovered_tavern_visit_city_return_and_revisit_survive_resume",
            "test_entry_reference_rolls_back_when_blocked_entry_save_fails",
            "test_exact_dynamic_venue_door_break_uses_authoritative_handler",
            "test_failed_autosave_rolls_back_turn_and_keeps_last_good_save",
            "test_failed_merchant_discovery_is_rolled_back_and_retry_commits_once",
            "test_failed_merchant_discovery_retries_once_from_a_fresh_resume",
            "test_failed_tavern_discovery_is_rolled_back_and_retry_commits_once",
            "test_failed_tavern_discovery_retries_once_from_a_fresh_resume",
            "test_failed_tavern_exit_after_resume_rolls_back_and_retries_once",
            "test_first_merchant_distinct_id_save_race_post_rollback_receipt_corrupt_error_is_safe",
            "test_first_merchant_distinct_id_save_race_post_rollback_receipt_storage_error_is_safe",
            "test_first_merchant_save_race_post_rollback_receipt_corrupt_error_is_safe",
            "test_first_merchant_save_race_post_rollback_receipt_storage_error_is_safe",
            "test_first_merchant_save_race_timeout_drains_worker_before_teardown",
            "test_first_merchant_search_distinct_id_race_rolls_back_and_retries_once",
            "test_first_merchant_search_race_retry_save_failure_restores_winner_and_retries_once",
            "test_first_merchant_search_same_id_changed_payload_race_rejects_loser",
            "test_first_merchant_search_same_id_race_rolls_back_and_replays_winner",
            "test_invalid_skill_check_projection_rolls_back_turn",
            "test_journal_survives_explicit_save_and_a_new_session_manager",
            "test_normal_death_rollback_does_not_rewrite_campaign_metadata",
            "test_ordinary_stonework_proposal_for_city_and_inn_is_accepted_and_persisted",
            "test_parent_detail_rejects_canonical_conflict_and_invalid_parents",
            "test_parent_detail_save_failure_rolls_back_state_rng_and_receipt",
            "test_public_turn_accepts_and_persists_parent_linked_scene_detail",
            "test_recovered_merchant_save_race_loser_timeout_drains_workers_before_teardown",
            "test_recovered_merchant_save_race_winner_timeout_drains_workers_before_teardown",
            "test_recovered_merchant_search_paused_winner_receipt_corrupt_error_is_safe",
            "test_recovered_merchant_search_paused_winner_receipt_storage_error_is_safe",
            "test_recovered_merchant_search_same_id_changed_payload_race_rejects_loser",
            "test_recovered_merchant_search_same_id_race_rolls_back_and_replays_winner",
            "test_recovered_merchant_search_save_race_rolls_back_and_retries_once",
            "test_reopened_city_ruler_question_does_not_answer_with_npc_identity",
            "test_reopened_declined_merchant_search_does_not_rediscover_or_duplicate",
            "test_reopened_declined_tavern_search_preserves_entities_and_history",
            "test_reopened_expired_conversation_answers_through_the_last_person",
            "test_reopened_merchant_search_with_equivalent_wording_reuses_saved_identities",
            "test_reopened_personal_questions_stay_bound_to_saved_npcs",
            "test_reopened_tavern_distance_question_preserves_entities_and_history",
            "test_stale_city_cannot_overwrite_merchant_discovery_but_can_replay",
            "test_stale_resumed_tavern_cannot_overwrite_saved_exit_but_can_replay",
            "test_stale_tavern_resume_refreshes_city_and_rejected_action_commits_once",
            "test_successful_turn_is_autosaved_with_history",
            "test_targetless_entry_reuses_failed_door_target_through_http",
            "test_targetless_open_workshop_entry_works_over_resumed_http_session",
            "test_turn_action_replays_after_resume_and_rejects_reused_payload",
            "test_unpunctuated_locked_followup_reaches_same_npc_door_context",
        ),
    },
    "api.tests.test_campaign_time": {
        "ClockApiTests": (
            "test_wait_atomic_replay_conflict_and_restart",
        ),
    },
    "api.tests.test_campaign_time_edges": {
        "EventEdgeApiTests": (
            "test_completed_long_rest_receipt_sql_failure_reopens_retries_and_replays",
            "test_completed_orc_short_rest_receipt_sql_failure_reopens_retries_and_replays",
            "test_expired_interrupted_rest_combat_exit_failed_save_rolls_back_then_reopens_retries_and_replays",
            "test_expired_interrupted_rest_decision_failed_save_reopens_retries_and_replays",
            "test_failed_post_combat_rest_fails_again_after_reopen_then_reopens_recovers_and_replays",
            "test_failed_post_combat_rest_reopens_retries_and_replays_after_another_reopen",
            "test_failed_save_rolls_back_time_event_progress_rng_and_receipt",
            "test_interrupted_long_rest_receipt_sql_failures_reopen_then_retry_and_replay",
            "test_interrupted_long_rest_repeated_save_failures_reopen_then_retry_and_replay",
            "test_interrupted_orc_short_rest_receipt_sql_failures_reopen_then_retry_and_replay",
            "test_interrupted_orc_short_rest_repeated_save_failures_reopen_then_retry_and_replay",
            "test_interrupted_rest_combat_exit_failed_save_rolls_back_then_reopens_retries_and_replays",
            "test_interrupted_rest_combat_failed_save_restores_pending_then_reopens_retries_and_replays",
            "test_interrupted_rest_decision_failed_save_restores_pending_then_retries_and_replays",
            "test_interrupted_rest_window_closes_in_real_combat_then_exit_survives_resume_and_replay",
            "test_interrupted_return_failed_autosave_rolls_back_before_retry_and_reload",
            "test_interrupted_return_save_resume_and_action_replay_charge_once",
            "test_old_interrupted_rest_replay_cannot_restore_resolved_encounter_after_resume",
            "test_old_interrupted_rest_replay_preserves_newer_recovery_after_resume",
            "test_pending_task_receipt_lost_response_and_restart_are_atomic",
        ),
    },
    "api.tests.test_coin_ask_persuasion": {
        "AskingInATurn": (
            "test_undo_gives_the_coin_back_and_lifts_the_wait",
        ),
    },
    "api.tests.test_compound_line": {
        "ALineWithTwoActsDoesBoth": (
            "test_one_undo_takes_back_both_parts",
        ),
        "AWalkThenTheRest": (
            "test_one_undo_takes_back_both_parts",
            "test_replayed_action_id_does_not_say_the_rest_again",
        ),
    },
    "api.tests.test_d003_out_of_turn_xp_line": {
        "OutOfTurnXpLine": (
            "test_undoing_the_next_turn_does_not_announce_the_award_again",
        ),
    },
    "api.tests.test_d107_open_action_gate": {
        "OpenActionGateTests": (
            "test_undo_cannot_overtake_an_open_turn",
        ),
    },
    "api.tests.test_d109_timing": {
        "ACrimeOrAThreatIsAskedFirst": (
            "test_a_yes_undone_or_spent_never_lets_the_same_line_through_unasked",
            "test_undo_of_the_asking_turn_forgets_the_question",
        ),
        "TestEachActInALineHasItsOwnWhen": (
            "test_unclear_persuasion_yes_replays_the_reading_and_rolls_the_check",
            "test_yes_replays_stored_reading",
        ),
    },
    "api.tests.test_d110_undo_after_lost_ack": {
        "TurnUndoAfterLostAck": (
            "test_committed_unconfirmed_turn_can_still_be_undone",
            "test_published_status_contract_names_every_status_field",
            "test_status_names_only_the_live_undo_target",
        ),
    },
    "api.tests.test_d115_undone_fight_question": {
        "UndoneFightQuestion": (
            "test_undone_fight_question_does_not_answer_a_later_yes",
            "test_undone_surrender_question_goes_back_with_its_turn",
        ),
    },
    "api.tests.test_d119_refused_preview_distance": {
        "RefusedPreviewDistanceTests": (
            "test_a_check_feature_refusal_after_a_passed_preview_leaves_no_opening_step",
            "test_a_model_refusal_after_a_passed_preview_leaves_no_opening_step",
            "test_a_refused_shot_does_not_make_the_last_turn_stale",
            "test_a_turn_rolled_back_after_its_snapshot_leaves_no_opening_step",
        ),
    },
    "api.tests.test_d124_replay_digest": {
        "ReplayDigestTests": (
            "test_retry_refuses_a_reply_that_no_longer_matches_its_digest",
            "test_untouched_reply_and_legacy_reply_without_digest_still_replay",
        ),
    },
    "api.tests.test_d139_skill_card_row_identity": {
        "SkillCardRowIdentity": (
            "test_an_undo_does_not_drop_the_next_dice_card",
            "test_the_card_stays_on_its_row_after_the_receipt_archive",
        ),
    },
    "api.tests.test_d162_undo_status_contract": {
        "UndoStatusContract": (
            "test_turn_id_status_still_carries_its_turn_reply_in_the_contract_shape",
            "test_undo_id_status_is_applied_without_a_turn_reply",
        ),
    },
    "api.tests.test_d189_lore_copy_stale": {
        "StaleLoreCopyTests": (
            "test_a_play_turn_does_not_stage_from_a_stale_lore_copy",
        ),
    },
    "api.tests.test_d203_heard_job_evidence": {
        "HeardJobEvidenceTests": (
            "test_target_felled_before_acceptance_is_kept_saved_and_counted_on_acceptance",
            "test_undoing_the_attack_that_felled_the_target_reopens_the_kept_step",
        ),
    },
    "api.tests.test_d207_written_purse": {
        "AStolenPurseComesBackOnUndo": (
            "test_undo_and_reload_give_back_the_purse_the_old_save_wrote",
        ),
    },
    "api.tests.test_d211_undone_fight_answer": {
        "UndoneFightAnswer": (
            "test_a_bare_yes_after_undoing_the_answer_starts_nothing",
            "test_the_same_blow_after_undoing_its_yes_is_asked_again",
        ),
    },
    "api.tests.test_d245_system_route_rows": {
        "UndoRowTests": (
            "test_undo_leaves_a_row",
        ),
    },
    "api.tests.test_d332_speech_repair": {
        "SpeechRepair": (
            "test_a_repaired_turn_is_undone_like_any_turn",
        ),
    },
    "api.tests.test_default_npc_targeting": {
        "DefaultNpcTargetingTests": (
            "test_default_new_place_is_campaign_scoped_replayable_and_cold_loadable",
            "test_default_npc_place_statement_keeps_attribution_after_resume_and_respects_locked_target",
            "test_greeting_keeps_the_visible_person_the_model_named_over_the_opening_happening",
            "test_greeting_the_happenings_person_with_others_visible_promotes_it_inside_the_turn",
            "test_harmless_gesture_survives_place_repair_over_http",
            "test_recovered_speech_and_stage_replay_as_one_grounded_transcript",
            "test_unapproved_player_motion_is_removed_but_harmless_gesture_survives",
        ),
    },
    "api.tests.test_dialogue_commitments": {
        "CommitmentTests": (
            "test_job_promise_without_job_record_rolls_back",
            "test_missing_commitment_fields_is_invalid_packet",
            "test_unbacked_generic_recommendation_rolls_back",
            "test_unbacked_named_recommendation_rolls_back",
        ),
        "EscortOnlyWhenAsked": (
            "test_a_replayed_walk_writes_the_field_once",
            "test_return_survives_reload",
            "test_undo_of_the_return_brings_him_back_to_the_inn",
            "test_undo_takes_the_escort_back_whole",
        ),
    },
    "api.tests.test_dialogue_live_context": {
        "LiveContextTests": (
            "test_disabled_trace_does_not_open_output_file",
            "test_invalid_commitment_does_not_persist_name_disclosure",
            "test_opt_in_trace_records_bound_request_and_raw_reply",
            "test_unwritable_trace_does_not_break_turn",
        ),
    },
    "api.tests.test_dialogue_place_commit": {
        "DialoguePlaceTests": (
            "test_action_replay_creates_once",
            "test_cross_settlement_proposal_not_committed",
            "test_factual_place_reply_commits_real_full_name",
            "test_failed_autosave_rolls_back_place_and_dialogue",
            "test_proposal_and_spoken_name_disagree_rolls_back",
        ),
    },
    "api.tests.test_dialogue_quest_offer": {
        "DialogueJobTests": (
            "test_conflicting_reward_promise_rolls_back",
            "test_missing_recipient_rejected_before_commitment",
            "test_offer_autosave_failure_rolls_back",
        ),
    },
    "api.tests.test_dialogue_relationships": {
        "RelationshipTests": (
            "test_failed_autosave_rolls_back_relationship",
            "test_relationship_survives_cold_resume",
        ),
    },
    "api.tests.test_dialogue_runtime": {
        "DialogueRuntimeTests": (
            "test_same_action_id_replays_without_second_model_call",
            "test_save_and_resume_retains_free_dialogue_and_exchange",
        ),
    },
    "api.tests.test_dilim0_undo_text": {
        "UndoOverHttp": (
            "test_a_player_typing_the_marker_is_not_shown_as_an_undo",
            "test_a_second_undo_in_a_row_is_refused_and_writes_nothing",
            "test_archiving_the_target_shows_the_undo_as_unverifiable",
            "test_the_flags_reach_detail_and_resume_but_never_the_save",
        ),
    },
    "api.tests.test_dilim1_save_repair": {
        "SaveRepair": (
            "test_a_lost_response_after_commit_replays_the_receipt_and_learns_once",
            "test_a_new_manager_resumes_and_the_recall_is_asked_there",
            "test_after_undo_the_told_line_is_in_no_speech_input",
            "test_null_memory_loads_remembers_and_saves_again",
            "test_undo_restores_decline_consumption_and_memory",
        ),
    },
    "api.tests.test_dilim4b_adventure_xp": {
        "AdventureXp": (
            "test_replayed_plan_pays_nothing_again",
            "test_reward_plan_failure_restores_gold_and_xp",
        ),
    },
    "api.tests.test_dilim4c_5_narrative_spells": {
        "NarrativeSpellHttp": (
            "test_mage_hand_receipt_store_resume_undo_and_one_fact",
        ),
    },
    "api.tests.test_economic_action_http": {
        "CancelIsNotUndo": (
            "test_cancel_does_not_undo_prior_travel",
        ),
        "ConfirmIsBoundToItsAction": (
            "test_unprepared_or_stale_offer_confirm_changes_nothing",
        ),
    },
    "api.tests.test_economic_dialogue": {
        "Wages": (
            "test_replayed_wage_event_does_not_count_day_twice",
        ),
    },
    "api.tests.test_economic_undo": {
        "UndoAndTheCard": (
            "test_offer_ids_are_not_reused_after_undo",
            "test_prepare_cancel_do_not_move_checkpoint",
            "test_pruned_cancelled_offer_not_revived_by_undo",
            "test_stale_confirm_then_undo_keeps_offer_cancelled",
            "test_undo_cancels_offers_prepared_after_target_turn",
            "test_undo_does_not_revive_cancelled_offer",
            "test_undo_real_turn_after_card_opened",
        ),
        "UndoAndTheWage": (
            "test_undo_wage_then_reearn_pays_once_net",
        ),
    },
    "api.tests.test_experimental_npc_dialogue": {
        "ExperimentalNpcDialogueTests": (
            "test_api_npc_reply_records_unknown_place_and_survives_save_resume",
            "test_api_unknown_place_recommendation_stays_rumor_through_save_resume",
            "test_experimental_answer_field_success_path_isolates_objective_and_commitment",
            "test_opt_in_free_speech_is_attributed_noncanonical_and_replayable",
            "test_opt_in_save_failure_rolls_back_and_retry_receipt_replays",
        ),
    },
    "api.tests.test_explicit_shop_creation": {
        "ShopTransactionTests": (
            "test_creation_replay_duplicate_resume_and_session_isolation",
            "test_failed_autosave_restores_complete_state_and_has_no_receipt",
        ),
    },
    "api.tests.test_f04_creation_authority": {
        "SearchTransactionTests": (
            "test_creation_replay_duplicate_resume_and_session_isolation",
            "test_empty_find_receipt_resume_and_no_downstream_quest",
            "test_failed_autosave_restores_complete_state_and_has_no_receipt",
            "test_search_save_failure_restores_rng_event_history_and_no_receipt",
        ),
    },
    "api.tests.test_free_attempts": {
        "FreeAttemptTests": (
            "test_the_plan_receipt_never_reaches_the_prompt_as_a_line_to_copy",
        ),
    },
    "api.tests.test_g27_old_inventory_branches": {
        "TestNewCampaignSwordRoundTrip": (
            "test_drop_save_load_and_undo_keep_one_sword",
            "test_take_and_its_undo_keep_one_sword",
        ),
    },
    "api.tests.test_heard_rumours_turn": {
        "MentionOverHttp": (
            "test_undo_removes_rumour_and_place",
            "test_undo_removes_the_second_speaker",
        ),
    },
    "api.tests.test_identity_entity_acceptance": {
        "NamesakeApiTests": (
            "test_namesake_pair_resume_replay_and_conflict",
        ),
    },
    "api.tests.test_intent_response_consistency": {
        "IntentResponseConsistencyTests": (
            "test_rejected_observation_decoration_preserves_native_scene_receipt",
        ),
    },
    "api.tests.test_journal_heard": {
        "SchemaAndUndo": (
            "test_undo_drops_heard_trail",
        ),
    },
    "api.tests.test_local_person_replay_review": {
        "LocalPersonReplayReviewTests": (
            "test_description_picks_the_described_person_when_two_people_are_in_the_scene",
            "test_later_description_finds_same_person_after_cold_restart",
            "test_rejected_proposal_is_replayed_without_creating_a_person",
            "test_same_action_id_elsewhere_never_returns_first_campaign_person",
            "test_same_action_id_replay_returns_receipt_without_new_work",
            "test_same_action_id_replay_survives_http_resume_and_cold_restart",
            "test_save_failure_leaves_no_person_and_retry_creates_exactly_one",
        ),
    },
    "api.tests.test_lr00_grounded_human": {
        "HumanP6Regressions": (
            "test_same_action_id_replays_without_a_second_roll",
            "test_uncommitted_city_departure_in_narration_is_rejected",
        ),
    },
    "api.tests.test_lr00_p2_concrete_results": {
        "ConcreteResultTests": (
            "test_canonical_door_inspection_stays_bound_after_save_resume",
            "test_missing_door_inspection_is_honest_without_blocking_other_investigation",
        ),
    },
    "api.tests.test_lr00_p3_local_place": {
        "LocalPlacePilotTests": (
            "test_place_survives_a_fresh_manager_resume",
        ),
    },
    "api.tests.test_lr00_p4_persistence": {
        "Lr00PersistenceTests": (
            "test_failed_save_rolls_back_the_new_place_and_a_retry_creates_it_once",
            "test_plan_window_and_place_survive_a_fresh_manager",
            "test_same_request_replays_exactly_and_creates_the_place_once",
        ),
    },
    "api.tests.test_lr00_p7_undo": {
        "UndoLastTurnTests": (
            "test_a_change_after_the_turn_makes_undo_stale",
            "test_no_undo_after_restart",
            "test_only_one_step_and_only_the_named_last_turn",
            "test_undo_replays_and_the_abandoned_turn_never_reapplies",
            "test_undo_restores_the_pre_turn_world_and_keeps_the_turn_as_evidence",
        ),
    },
    "api.tests.test_main_route_aliases": {
        "DeathRollbackWritesNoJournalTests": (
            "test_journal_not_written_on_death_rollback",
            "test_the_same_turn_without_a_rollback_does_write_the_journal",
        ),
        "TurnIndexAndUndoTests": (
            "test_a_turn_advances_the_index_once_and_undo_restores_it",
        ),
    },
    "api.tests.test_meaning_boundary_acceptance": {
        "DefaultSpeechBoundaryNegatives": (
            "test_default_save_rollback_and_replay",
        ),
        "MeaningBoundaryTests": (
            "test_default_speech_schema_attribution_pair_and_replay_without_optin",
        ),
    },
    "api.tests.test_model_failure_never_locks": {
        "EveryModelCallFailsSoftly": (
            "test_a_saved_receipt_is_never_closed_as_refused",
        ),
    },
    "api.tests.test_narrated_pickup": {
        "SceneOverHttp": (
            "test_take_survives_reload_once_and_undo_removes_it",
        ),
    },
    "api.tests.test_narration_receipt_contract": {
        "ReceiptContractTests": (
            "test_both_prompt_projections_keep_visible_and_exclude_private_features",
            "test_explicit_invalid_claim_is_not_recovered_from_scene_text",
            "test_hidden_scene_description_is_not_sent_to_model",
            "test_real_receipt_save_failure_restores_state_and_history",
            "test_real_receipt_save_fresh_resume_same_action_replay",
            "test_real_registry_visible_shelf_native_receipt_and_model_context",
            "test_unsupported_ruler_decoration_preserves_observed_receipt",
        ),
    },
    "api.tests.test_narration_source_record": {
        "FileWithoutTheSourceTable": (
            "test_a_refused_save_does_not_leave_the_table_behind",
            "test_a_save_without_a_source_lands_and_leaves_the_file_as_it_was",
            "test_undo_still_works_and_its_rows_come_back_without_sources",
        ),
        "JoinedEventSource": (
            "test_the_click_row_and_its_undo_are_engine_rows",
        ),
        "TypedTurnSource": (
            "test_a_replayed_action_answers_alike_and_another_body_is_refused_with_rows_unchanged",
            "test_undo_keeps_every_source_on_its_own_row_and_survives_a_reload",
        ),
    },
    "api.tests.test_npc_daily_routine": {
        "RoutineHttpTests": (
            "test_cold_resume_retains_schedule_and_does_not_catch_up",
            "test_conversation_time_is_fixed_replayable_and_not_wall_clock",
        ),
    },
    "api.tests.test_npc_initiative": {
        "InitiativeHttpTests": (
            "test_exploration_can_include_one_contextual_initiative_and_replay",
        ),
    },
    "api.tests.test_npc_p2_continuity": {
        "NpcP2ContinuityTests": (
            "test_continuity_conversation_survives_save_and_resume",
            "test_live2_garbage_tail_after_closing_brace_is_cut_and_speech_kept",
            "test_live3_a_fresh_topic_question_keeps_the_rumor_available",
        ),
    },
    "api.tests.test_npc_paired_history": {
        "PairedHistoryTests": (
            "test_native_pair_save_failure_rolls_back_before_retry",
            "test_pair_history_resume_and_replay_do_not_duplicate",
            "test_resumed_session_replay_preserves_pair_history_state_and_rng",
        ),
    },
    "api.tests.test_npc_player_address": {
        "NpcPlayerAddressTests": (
            "test_disclosed_name_survives_save_resume",
            "test_fresh_identity_and_day_are_both_answerable_after_introduction",
        ),
    },
    "api.tests.test_persistence_idempotency": {
        "PersistenceIdempotencyTests": (
            "test_legacy_v3_upgrade_preserves_payload_receipt_and_rng",
            "test_stale_request_rejects_before_resolution_then_explicit_resume_refreshes",
        ),
    },
    "api.tests.test_play_turn_branches": {
        "PlayTurnBranches": (
            "test_committed_id_replays_and_conflicts_on_other_payload",
            "test_death_rollback_keeps_journal_and_memory",
            "test_death_rollback_skips_the_journal_update",
            "test_plain_turn_writes_journal_and_memory",
            "test_player_cannot_act_answers_with_the_fallback_turn",
            "test_refused_id_replays_refusal_and_conflicts_on_other_payload",
            "test_success_commits_receipt_and_undo_point",
        ),
    },
    "api.tests.test_repair_repetition_acceptance": {
        "RepeatedAnswerApiTests": (
            "test_two_new_turns_keep_answers_and_replay_does_not_consume",
        ),
    },
    "api.tests.test_road_on": {
        "RoadWarningDoesNotStopTheWalk": (
            "test_undo_puts_location_time_and_warned_flag_back",
        ),
    },
    "api.tests.test_roadmap_c06_level5_http": {
        "LevelFiveHttpTests": (
            "test_outer_turn_save_failure_restores_pre_award_format_and_remains_usable",
        ),
    },
    "api.tests.test_roadmap_k04": {
        "TimeSkipTests": (
            "test_reload_and_retry_never_resume_the_remainder_by_themselves",
            "test_timeskip_stops_before_player_commitment",
        ),
    },
    "api.tests.test_roadmap_r02_backend": {
        "RoadmapR02BackendTests": (
            "test_a_new_tab_or_relogin_finds_the_committed_move_in_the_authoritative_history",
            "test_a_receipt_can_never_be_committed_for_an_action_id_that_was_durably_refused",
            "test_a_refusal_without_a_durable_record_makes_no_never_applied_claim",
            "test_a_rolled_back_engine_failure_is_also_durable",
            "test_an_uncertain_persistence_failure_is_closed_only_by_the_players_server_proven_abandon",
            "test_commit_then_lost_reply_replays_the_same_receipt_once",
            "test_engine_time_failure_restores_what_the_engine_changed_before_raising",
            "test_failed_restore_is_never_called_not_applied",
            "test_fresh_manager_resume_replays_the_persisted_receipt_without_applying_again",
            "test_generic_engine_failure_after_rollback_is_tombstoned",
            "test_invalid_engine_result_after_rollback_is_tombstoned",
            "test_journal_failure_after_rollback_is_tombstoned",
            "test_late_original_after_the_retry_committed_replays_instead_of_applying_twice",
            "test_lore_authority_state_is_restored_on_engine_time_and_post_engine_failures",
            "test_narrative_memory_failure_after_rollback_is_tombstoned",
            "test_persistence_failure_after_the_receipt_committed_makes_no_never_applied_claim",
            "test_retry_during_the_original_waits_and_never_sees_an_absent_receipt",
            "test_rolled_back_failures_really_restore_what_the_engine_changed",
            "test_rolled_back_persistence_failure_stays_unresolved_and_retries_with_the_same_id",
            "test_transient_model_outage_closes_the_id_and_a_new_id_runs",
        ),
    },
    "api.tests.test_roadmap_r02_intents": {
        "RoadmapR02IntentTests": (
            "test_a_stale_claimer_never_removes_the_intent_another_session_is_running",
            "test_a_stale_tab_is_rejected_before_it_can_claim_an_intent_and_never_blocks_the_live_tab",
            "test_abandon_closes_an_open_intent_and_a_late_original_can_never_apply",
            "test_abandon_during_a_running_turn_keeps_identity_and_does_not_guess",
            "test_effect_then_lost_terminal_is_reconciled_from_the_stored_receipt",
            "test_intent_without_effect_survives_a_restart_and_blocks_another_uuid",
        ),
    },
    "api.tests.test_roadmap_r04_commit_boundary": {
        "CommitBoundaryTests": (
            "test_commit_boundary_never_splits_receipt_and_state",
            "test_lost_ack_keeps_every_live_cache_on_the_committed_revision",
            "test_older_database_without_commit_metadata_is_upgraded_and_old_receipts_stay_readable",
            "test_resolved_but_commit_unknown_is_not_success_and_reconciles_to_one_revision",
            "test_restart_returns_the_same_result_digest_and_state",
            "test_undo_with_a_lost_ack_does_not_split_runtime_from_storage",
        ),
    },
    "api.tests.test_roadmap_r05_quarantine": {
        "DoubleFaultQuarantineTests": (
            "test_a_new_process_resumes_clean_durable_truth_without_the_dirty_flag",
            "test_a_restore_that_silently_does_not_restore_also_quarantines",
        ),
    },
    "api.tests.test_roadmap_r06_failure_phase": {
        "FailurePhaseIntegrationTests": (
            "test_failure_phase_preserves_committed_result",
            "test_stale_storage_and_quarantine_answer_with_distinct_codes",
        ),
    },
    "api.tests.test_roadmap_r08": {
        "ArchivedReceiptTests": (
            "test_archived_receipt_never_reexecutes_old_action",
        ),
    },
    "api.tests.test_route_focus_regressions": {
        "RouteFocusRegressionTests": (
            "test_empty_search_save_failure_retry_one_person",
            "test_end_clears_focus_reopen",
            "test_rejected_search_proposal_preserves_people_and_replay",
            "test_rejected_wrong_speaker_and_save_failure_preserve_focus",
            "test_search_active_npc_reuse_cold_replay",
        ),
    },
    "api.tests.test_runtime_health_maintenance": {
        "MerchantFixtureIsolationTests": (
            "test_repeated_merchant_fixture_restores_uuid_and_engine_model_bindings",
        ),
    },
    "api.tests.test_skill_result_pipeline_regression": {
        "PersistedSkillReceiptProjectionTests": (
            "test_historical_text_only_record_without_any_receipt_remains_readable",
            "test_real_turn_skill_result_survives_detail_save_and_resume",
            "test_same_campaign_same_turn_receipt_identity_and_legacy_isolation",
        ),
    },
    "api.tests.test_spell_preparation_4c2": {
        "PrepareWithTurnsUndoRestAndResume": (
            "test_a_preparation_after_a_turn_makes_that_turns_undo_stale",
            "test_undoing_a_turn_after_a_preparation_keeps_the_list",
        ),
    },
    "api.tests.test_spell_scope": {
        "SpellApiTests": (
            "test_http_prose_is_not_mechanical_authority_and_rejections_do_not_persist",
        ),
    },
    "api.tests.test_stage10b_model_boundary": {
        "ModelBoundaryTests": (
            "test_creation_replay_duplicate_resume_and_session_isolation",
            "test_failed_autosave_restores_complete_state_and_has_no_receipt",
            "test_resolved_transport_failure_persists_and_replays_without_retry",
            "test_resolved_transport_failure_survives_windows_legacy_console",
        ),
    },
    "api.tests.test_stage_profile_contract": {
        "PublicDetailHttpTests": (
            "test_native_public_detail_prompt_response_cold_replay",
        ),
    },
    "api.tests.test_step0_commit_failures": {
        "Step0CommitFailureTests": (
            "test_response_build_failure_restores_live_and_durable",
            "test_silent_rng_restore_error_quarantines",
            "test_undo_then_old_action_does_not_reapply",
        ),
    },
    "api.tests.test_thread_hiring": {
        "HiringTable": (
            "test_a_broken_shift_rolls_back_the_engines_whole_runtime_snapshot",
        ),
    },
    "api.tests.test_town_knowledge": {
        "PointingGoesSomewhere": (
            "test_a_save_from_before_threads_resumes_and_gains_them_on_its_first_talk",
            "test_threads_survive_save_and_resume",
        ),
        "ThroughTheRealTurn": (
            "test_a_save_from_before_threads_resumes_and_gains_them_on_its_first_talk",
            "test_threads_survive_save_and_resume",
        ),
    },
    "api.tests.test_town_portrait": {
        "TownPortrait": (
            "test_undo_removes_portrait",
        ),
    },
    "api.tests.test_turn_autosave_rollback": {
        "TurnAutosaveRollback": (
            "test_campaign_error_site_stale",
            "test_campaign_error_site_stale_with_other_receipt",
            "test_campaign_error_site_storage",
            "test_other_error_site",
        ),
    },
    "api.tests.test_turn_long_functions_pin": {
        "TestTurnIndexAndUndoPin": (
            "test_ordinary_turn_counts_once_and_undo_restores_it",
        ),
    },
    "api.tests.test_turn_rollback_sites": {
        "TurnRollbackSites": (
            "test_every_turn_end_increments_once_and_undo_restores_it",
            "test_journal_site",
            "test_journal_site_combat_body",
            "test_journal_site_skill_check_body",
            "test_lore_evidence_site",
            "test_narrative_memory_site",
            "test_response_site",
        ),
    },
    "api.tests.test_undo_names_turn": {
        "UndoSentenceOverHttp": (
            "test_undoing_a_moneyless_turn_says_nothing_about_the_purse",
        ),
    },
    "api.tests.test_wave3_interaction_modes": {
        "Wave3InteractionModeApiTests": (
            "test_mode_is_part_of_receipt_identity_and_replay_has_no_effects",
            "test_omitted_mode_keeps_legacy_receipt_hash_and_null_replay",
        ),
    },
    "api.tests.test_wizard_cleric_4c3": {
        "UndoWithALevelUpWindow": (
            "test_undo_of_a_turn_restores_the_open_level_up_window",
        ),
    },
    "api.tests.test_world_reactions": {
        "StolenBurntAndBroken": (
            "test_a_job_left_undone_is_remembered_and_passed_on",
        ),
    },
}

# module -> class -> the tests whose fake sits above the adapter (the ``ollama`` module
# itself, or a patch of ``game.ollama.chat``): the reply the line's reading got is made
# usable (see read_once_with_a_front)
ABOVE_THE_ADAPTER: dict[str, dict[str, tuple[str, ...]]] = {
    "api.tests.test_bounded_encounter": {
        "CloudJauntRegressionTests": (
            "test_compound_failure_restores_cloud_jaunt_anchor_and_use",
        ),
        "HttpPersistenceAcceptanceTests": (
            "test_action_id_conflict_is_not_a_second_turn",
            "test_receipt_replay_after_restart_has_no_second_rng_or_state_mutation",
            "test_save_resume_after_process_restart_retains_all_canonical_state",
        ),
        "OwnerUncertaintyTests": (
            "test_unlocated_player_movement_cannot_keep_stale_geometry",
        ),
        "ReadiedMovementRegressionTests": (
            "test_failed_compound_reaction_restores_geometry_resources_and_rng",
            "test_http_readied_move_invalidates_geometry_and_survives_resume_replay",
        ),
    },
    "api.tests.test_bounded_native_attack": {
        "BoundedNativeAttackTests": (
            "test_draw_attack_uses_existing_native_mechanics_without_model_and_replays",
            "test_failed_draw_rolls_back_and_records_no_receipt",
        ),
    },
    "api.tests.test_campaign_time": {
        "ClockTests": (
            "test_save_resume_isolation_and_corrupt_time_rejection",
            "test_window_long_action_missed_aftermath_and_idempotent_effect",
        ),
    },
    "api.tests.test_campaign_time_edges": {
        "EventEdgeTests": (
            "test_same_time_independent_events_survive_a_decision_stop",
        ),
    },
    "api.tests.test_dialogue_live_context": {
        "LiveContextTests": (
            "test_failed_reply_does_not_persist_name_disclosure",
        ),
    },
    "api.tests.test_dialogue_runtime": {
        "DialogueRuntimeTests": (
            "test_malformed_reply_is_explicit_technical_error_and_rolls_back",
        ),
    },
    "api.tests.test_dilim4c_4b_fix1_dice": {
        "StaleRecord": (
            "test_a_stale_record_cannot_be_dropped",
        ),
    },
    "api.tests.test_f04_n08_api_resume_context": {
        "N08ApiPersistenceContext": (
            "test_claim_not_verified_after_sqlite_resume_and_next_provider_context",
        ),
    },
    "api.tests.test_f04_transient_narration_memory": {
        "TransientNarrationMemoryAcceptanceTests": (
            "test_rejected_narration_stays_noncanonical_after_campaign_restart",
        ),
    },
    "api.tests.test_immersion_narration": {
        "CourtyardNarrationTests": (
            "test_entry_keeps_distance_without_command_and_replays_original_receipt",
        ),
    },
    "api.tests.test_narration_receipt_contract": {
        "ExactSkillReceiptTests": (
            "test_rejected_lore_keeps_exact_skill_result_and_protected_state",
        ),
    },
    "api.tests.test_route_focus_regressions": {
        "RouteFocusRegressionTests": (
            "test_topic_change_clears_focus_cold_replay",
        ),
    },
    "api.tests.test_runtime_health_maintenance": {
        "CheckpointFailureRollbackTests": (
            "test_engine_failure_after_normal_death_checkpoint_restores_all_owners",
            "test_model_failure_after_normal_death_checkpoint_restores_all_owners",
        ),
    },
    "api.tests.test_stability_repairs": {
        "NarrationAndCoreTests": (
            "test_seeded_trace_is_stable_across_two_runs",
        ),
    },
}

_SEND: Callable[..., Any] = AuthenticatedOllamaAdapter._send_local
_READ_ONCE = front_proposal.read_once
# the readings a twin answered usable (the engine notes no route for some lines)
answered: list[str] = []


def usable(response: object) -> object:
    """Give the classifier reply a fake scripted a usable ``front``; else leave it."""
    reply = cast("dict[str, Any]", response)
    try:
        packet = json.loads(reply["message"]["content"])
    except (KeyError, TypeError, ValueError):
        return response
    if not isinstance(packet, dict) or "front" in packet:
        return response
    packet["front"] = json.loads(front_reply()["message"]["content"])["front"]
    content = json.dumps(packet, ensure_ascii=False)
    return {**reply, "message": {**reply["message"], "content": content}}


def refuses_the_model(error: AssertionError) -> bool:
    """Tell a fake that refuses every model call from the test's own assertion."""
    unscripted = isinstance(error, front_reading.UnscriptedReadingError)
    return unscripted or "model" in str(error).lower()


def send_with_a_usable_reading(
    self: object, args: object, call: Mapping[str, object], *rest: object,
) -> object:
    """Run ``_send_local``; make a classifier reading the fake answered usable."""
    if call_kind(call.get("format")) != "front":
        return _SEND(self, args, call, *rest)
    try:
        reply = usable(_SEND(self, args, call, *rest))
    except AssertionError as error:
        if not refuses_the_model(error):
            raise
        reply = front_reply()  # a fake that refuses every call: reading names nobody
    answered.append("adapter")
    return reply


def read_once_with_a_front(
    session: object, line: object, ask_model: Callable[[], object],
) -> object:
    """Read the line once; the reply (a failed one too) gains a usable ``front``.

    No call is added. For a test whose fake sits above the adapter (the ``ollama``
    module itself, or a patch of ``game.ollama.chat``), where
    ``send_with_a_usable_reading`` never runs.
    """
    def ask() -> object:
        reply = ask_model()
        if not isinstance(reply, dict) or "front" in reply:
            return reply
        front = json.loads(front_reply()["message"]["content"])["front"]
        answered.append("read_once")
        kept = {k: v for k, v in reply.items() if k != "classifier_unusable"}
        return kept | {"front": front}

    return _READ_ONCE(session, line, ask)


def twin_of(
    original: type[unittest.TestCase],
    names: tuple[str, ...],
    name: str,
    *,
    above_the_adapter: bool = False,
) -> type[unittest.TestCase]:
    """Make ``original`` run only ``names``, flag on and every reading usable.

    After the test, a fallback route fails it, and so does a run where no reading was
    usable (neither fallback nor skipped): a twin that never reads proves nothing. The
    class takes the global ``name`` so its test ids select it.
    """
    hidden = dict.fromkeys(attr for attr in dir(original) if attr.startswith("test"))
    for test_name in names:
        hidden.pop(test_name)

    def set_up(self: unittest.TestCase) -> None:
        self.enterContext(patch.dict(os.environ, {front_proposal.FLAG: "1"}))
        self.enterContext(patch.object(front_reading, "usable_twin", new=True))
        adapter = AuthenticatedOllamaAdapter
        self.enterContext(
            patch.object(adapter, "_send_local", send_with_a_usable_reading))
        if above_the_adapter:
            self.enterContext(
                patch.object(front_proposal, "read_once", read_once_with_a_front))
        watch = RouteWatch(self)
        seen = len(answered)
        self.addCleanup(lambda: self.assertEqual(
            watch.fell_back(), [], f"a reading failed or was unusable: {watch.routes}"))
        self.addCleanup(lambda: self.assertTrue(
            len(answered) > seen or len(watch.routes) > len(watch.unusable()),
            f"no usable reading happened: {watch.routes}"))
        original.setUp(self)

    members = {**hidden, "setUp": set_up, "__module__": __name__, "__qualname__": name}
    return type(name, (original,), members)


def twins() -> dict[str, type[unittest.TestCase]]:
    """Make every twin class, named by its module and class so no two share a name."""
    made = {}
    for table, above in ((TWINS, False), (ABOVE_THE_ADAPTER, True)):
        for module, classes in table.items():
            loaded = importlib.import_module(module)
            for class_name, names in classes.items():
                name = f"{module.rpartition('.')[2]}__{class_name}{'__above' * above}"
                made[name] = twin_of(
                    getattr(loaded, class_name), names, name, above_the_adapter=above)
    return made


class PersonReadingClient(campaign_api.CapturingConversationContextClient):
    """The conversation test's fake: its front reading names the person talked to."""

    person_id = "npc_marek_atomic_conversation"

    def chat(self, *args: object, **kwargs: object) -> object:
        """Answer the reading; every other call is the test's own fake's."""
        if call_kind(kwargs.get("format")) != "front":
            return super().chat(*args, **kwargs)
        self.chat_calls = self.chat_calls + 1
        self.kinds.append("front")
        return front_reply({"kind": "speak_to", "person_id": self.person_id})


def speech_for_intent(*kinds: str) -> list[str]:
    """Give ``with_reading`` for a line sent to the person (speech for intent)."""
    return front_reading.with_reading(
        *("speech" if kind == "intent" else kind for kind in kinds))


def named_twins() -> dict[str, type[unittest.TestCase]]:
    """Make the twin of the conversation save-failure test (the reading names him)."""
    test = (
        "test_npc_conversation_save_failure_rolls_back_and_receipt_replay_skips_model")
    name = "NpcConversationSaveFailureUsableReading"
    base = twin_of(campaign_api.CampaignApiTests, (test,), name)

    def set_up(self: unittest.TestCase) -> None:
        self.enterContext(patch.object(
            campaign_api, "CapturingConversationContextClient", PersonReadingClient))
        self.enterContext(patch.object(campaign_api, "read_first", speech_for_intent))
        base.setUp(self)

    members = {"setUp": set_up, "__module__": __name__, "__qualname__": name}
    return {name: type(name, (base,), members)}


def narration_fails(*_args: object, **kwargs: object) -> object:
    """Fake the shop boundary: the reading works, only the narration call fails."""
    if call_kind(kwargs.get("format")) == "front":
        return {"message": {"content": "{}"}}
    message = "private-sentinel"
    raise RuntimeError(message)


def boundary_twins() -> dict[str, type[unittest.TestCase]]:
    """Make the twin of the resolved-transport save-failure test.

    The original fails every call, the reading too (a lost provider, which
    ``test_before_resolution_failure_restores_state_rng_and_has_no_receipt`` keeps).
    Here the reading answers and only the narration fails, as the sibling test of the
    same file scripts it.
    """
    test = "test_resolved_transport_failure_still_rolls_back_if_save_fails"
    name = "ModelBoundaryResolvedSaveFailureUsableReading"
    base = twin_of(boundary.ModelBoundaryTests, (test,), name)

    async def twin_test(self: unittest.IsolatedAsyncioTestCase) -> None:
        cast("Any", self).model.chat.side_effect = narration_fails
        original = boundary.ModelBoundaryTests
        await original.test_failed_autosave_restores_complete_state_and_has_no_receipt(
            self)

    members = {test: twin_test, "__module__": __name__, "__qualname__": name}
    return {name: type(name, (base,), members)}


globals().update(twins())
globals().update(named_twins())
globals().update(boundary_twins())
