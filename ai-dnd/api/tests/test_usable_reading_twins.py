"""Usable-reading twins of the save-failure, replay, receipt and Undo tests (D-410 option b, K12).

Flag on, most of these tests run the engine over a fake model that has no front reading for the line: the reading is
swallowed and the old chain answers (the path ``front_reading.UnscriptedReadingError`` names). That is a real path, but
it is not the path local play takes with a working model. Each test below runs again here, unchanged, with the front
reading on and answering usable (``unclear``) next to the classifier fields the test's own fake already scripts, so the
reading is the classifier's answer (no ``intent`` call of its own, see ``front_reading.with_reading``). A fake that refuses the reading (none scripted) gets the
plain ``unclear`` one. A reading that fails or comes back invalid fails the twin: loudly, not swallowed.
"""
from __future__ import annotations

import importlib
import json
import os
import unittest
from typing import Any
from unittest.mock import patch

import front_proposal
from api.ollama_adapter import AuthenticatedOllamaAdapter
from api.tests import front_reading
from api.tests import test_campaign_api as campaign_api
from api.tests.front_reading import RouteWatch, call_kind, front_reply

# module -> class -> the tests that get a twin (found by a flag-on scan: a failed reading in a save, replay or Undo test)
TWINS: dict[str, dict[str, tuple[str, ...]]] = {
    "api.tests.test_action_economy_end_turn": {
        "EndTurnNarrationApiTests": (
            "test_end_turn_response_and_saved_receipt_keep_ordered_narration",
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
    "api.tests.test_authored_dungeon": {
        "DungeonTests": (
            "test_failed_autosave_rolls_back_graph_and_retry_uses_same_action",
            "test_failed_traversal_save_restores_location_scene_clock_rng_and_receipt",
            "test_replay_conflict_and_restart_keep_same_transition_once",
        ),
    },
    "api.tests.test_campaign_api": {
        "CampaignApiTests": (
            "test_city_observation_and_discovery_receipts_survive_resume",
            "test_entry_reference_rolls_back_when_blocked_entry_save_fails",
            "test_failed_autosave_rolls_back_turn_and_keeps_last_good_save",
            "test_failed_merchant_discovery_is_rolled_back_and_retry_commits_once",
            "test_failed_tavern_discovery_is_rolled_back_and_retry_commits_once",
            "test_first_merchant_distinct_id_save_race_post_rollback_receipt_corrupt_error_is_safe",
            "test_first_merchant_distinct_id_save_race_post_rollback_receipt_storage_error_is_safe",
            "test_first_merchant_save_race_post_rollback_receipt_corrupt_error_is_safe",
            "test_first_merchant_save_race_post_rollback_receipt_storage_error_is_safe",
            "test_first_merchant_search_race_retry_save_failure_restores_winner_and_retries_once",
            "test_first_merchant_search_same_id_race_rolls_back_and_replays_winner",
            "test_normal_death_rollback_does_not_rewrite_campaign_metadata",
            "test_parent_detail_save_failure_rolls_back_state_rng_and_receipt",
            "test_recovered_merchant_search_paused_winner_receipt_corrupt_error_is_safe",
            "test_recovered_merchant_search_paused_winner_receipt_storage_error_is_safe",
            "test_recovered_merchant_search_same_id_race_rolls_back_and_replays_winner",
            "test_stale_city_cannot_overwrite_merchant_discovery_but_can_replay",
            "test_stale_resumed_tavern_cannot_overwrite_saved_exit_but_can_replay",
            "test_successful_turn_is_autosaved_with_history",
            "test_turn_action_replays_after_resume_and_rejects_reused_payload",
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
    "api.tests.test_counter_keep_change": {
        "KeepChangeHttp": (
            "test_goods_only_purchase_beside_an_open_card_undoes_and_resumes",
        ),
    },
    "api.tests.test_counter_tip": {
        "KeepTheChangeOverHttp": (
            "test_tipped_buy_replay_is_byte_identical_and_pays_once",
            "test_undo_restores_purse_vendor_goods_and_the_offer",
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
    "api.tests.test_d203_heard_job_evidence": {
        "HeardJobEvidenceTests": (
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
    "api.tests.test_d234_combat_undo": {
        "CombatTurnUndo": (
            "test_the_turn_that_starts_a_fight_is_undone_to_peace",
        ),
    },
    "api.tests.test_d245_system_route_rows": {
        "UndoRow": (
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
            "test_recovered_speech_and_stage_replay_as_one_grounded_transcript",
        ),
    },
    "api.tests.test_dialogue_commitments": {
        "EscortOnlyWhenAsked": (
            "test_a_replayed_walk_writes_the_field_once",
            "test_undo_of_the_return_brings_him_back_to_the_inn",
            "test_undo_takes_the_escort_back_whole",
        ),
    },
    "api.tests.test_dialogue_place_commit": {
        "DialoguePlaceTests": (
            "test_action_replay_creates_once",
            "test_failed_autosave_rolls_back_place_and_dialogue",
        ),
    },
    "api.tests.test_dialogue_quest_offer": {
        "DialogueJobTests": (
            "test_offer_autosave_failure_rolls_back",
        ),
    },
    "api.tests.test_dialogue_relationships": {
        "RelationshipTests": (
            "test_failed_autosave_rolls_back_relationship",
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
            "test_after_undo_the_told_line_is_in_no_speech_input",
            "test_undo_restores_decline_consumption_and_memory",
        ),
    },
    "api.tests.test_dilim4b_adventure_xp": {
        "AdventureXp": (
            "test_replayed_plan_pays_nothing_again",
        ),
    },
    "api.tests.test_dilim4c_5_narrative_spells": {
        "NarrativeSpellHttp": (
            "test_mage_hand_receipt_store_resume_undo_and_one_fact",
        ),
    },
    "api.tests.test_door_tool_acceptance": {
        "DoorToolAcceptance": (
            "test_explicit_unknown_door_keeps_absence_receipt",
            "test_tools_failure_uses_rng_and_replay_once",
            "test_tools_required_receipt_replay_has_no_second_consumption",
            "test_tools_success_uses_rng_and_replay_once",
        ),
    },
    "api.tests.test_economic_action_http": {
        "CancelIsNotUndo": (
            "test_cancel_does_not_undo_prior_travel",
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
    "api.tests.test_equipment_economy_http": {
        "EquipmentHttpTests": (
            "test_failed_autosave_restores_inventory_consent_equipment_and_rng",
            "test_transfer_replay_conflict_and_restart",
        ),
    },
    "api.tests.test_equipment_native": {
        "NativeEquipmentHttpTests": (
            "test_failed_autosave_restores_inventory_consent_equipment_and_rng",
            "test_native_request_replay_conflict_resume_and_save_failure",
            "test_transfer_replay_conflict_and_restart",
        ),
    },
    "api.tests.test_experimental_npc_dialogue": {
        "ExperimentalNpcDialogueTests": (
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
    "api.tests.test_exploration_boundaries": {
        "BoundaryTests": (
            "test_tracking_confined_600_and_outdoors_3600_and_replay",
        ),
    },
    "api.tests.test_exploration_package": {
        "ExplorationPackageTests": (
            "test_failed_autosave_restores_rng_clock_doors_and_knowledge",
            "test_travel_advances_once_and_replay_survives_reopening",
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
    "api.tests.test_initiative": {
        "InitiativeApiTests": (
            "test_duplicate_combat_start_receipt_never_rerolls",
        ),
    },
    "api.tests.test_integ_review_fixes": {
        "AStaleCardIsHiddenNotChanged": (
            "test_direct_goods_purchase_hides_the_bound_card_but_keeps_it_stored_for_undo",
        ),
    },
    "api.tests.test_intent_response_consistency": {
        "IntentResponseConsistencyTests": (
            "test_rejected_observation_decoration_preserves_native_scene_receipt",
        ),
    },
    "api.tests.test_interaction_adventure": {
        "InteractionApiContracts": (
            "test_compound_plan_failed_save_rolls_back_and_other_session_is_unchanged",
            "test_generation_replay_never_creates_another_thread_or_consumes_rng",
            "test_goal_promise_receipt_replay_conflict_restart_and_campaign_isolation",
            "test_optative_plan_http_preserves_world_rng_replay_and_resume",
            "test_save_failure_rolls_back_new_goals_events_rng_and_receipt",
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
        ),
    },
    "api.tests.test_lr00_p4_persistence": {
        "Lr00PersistenceTests": (
            "test_failed_save_rolls_back_the_new_place_and_a_retry_creates_it_once",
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
            "test_conversation_time_is_fixed_replayable_and_not_wall_clock",
        ),
    },
    "api.tests.test_npc_initiative": {
        "InitiativeHttpTests": (
            "test_exploration_can_include_one_contextual_initiative_and_replay",
        ),
    },
    "api.tests.test_npc_paired_history": {
        "PairedHistoryTests": (
            "test_native_pair_save_failure_rolls_back_before_retry",
            "test_pair_history_resume_and_replay_do_not_duplicate",
            "test_resumed_session_replay_preserves_pair_history_state_and_rng",
        ),
    },
    "api.tests.test_persistence_idempotency": {
        "PersistenceIdempotencyTests": (
            "test_legacy_v3_upgrade_preserves_payload_receipt_and_rng",
        ),
    },
    "api.tests.test_play_turn_branches": {
        "PlayTurnBranches": (
            "test_committed_id_replays_and_conflicts_on_other_payload",
            "test_death_rollback_keeps_journal_and_memory",
            "test_death_rollback_skips_the_journal_update",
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
    "api.tests.test_scene_transaction_contract": {
        "SceneTransactionContractTests": (
            "test_committed_response_loss_replays_without_second_effect",
            "test_uncertain_commit_checks_receipt_before_reexecution",
        ),
    },
    "api.tests.test_shop_trade_http": {
        "ShopTradeHttpTests": (
            "test_buy_replay_conflict_resume_and_stale_offer",
            "test_failed_autosave_restores_purse_goods_stock_and_offer",
        ),
    },
    "api.tests.test_skill_result_pipeline_regression": {
        "PersistedSkillReceiptProjectionTests": (
            "test_historical_text_only_record_without_any_receipt_remains_readable",
            "test_same_campaign_same_turn_receipt_identity_and_legacy_isolation",
        ),
    },
    "api.tests.test_spell_preparation_4c2": {
        "PrepareWithTurnsUndoRestAndResume": (
            "test_a_preparation_after_a_turn_makes_that_turns_undo_stale",
            "test_undoing_a_turn_after_a_preparation_keeps_the_list",
        ),
    },
    "api.tests.test_stage10b_model_boundary": {
        "ModelBoundaryTests": (
            "test_creation_replay_duplicate_resume_and_session_isolation",
            "test_failed_autosave_restores_complete_state_and_has_no_receipt",
            "test_resolved_transport_failure_persists_and_replays_without_retry",
        ),
    },
    "api.tests.test_step0_commit_failures": {
        "Step0CommitFailureTests": (
            "test_undo_then_old_action_does_not_reapply",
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

_SEND = AuthenticatedOllamaAdapter._send_local


def usable(response: Any) -> Any:
    """The classifier reply a fake scripted, with a usable ``front`` beside it; anything else comes back as it was."""
    try:
        packet = json.loads(response["message"]["content"])
        if not isinstance(packet, dict) or "front" in packet:
            return response
        packet["front"] = json.loads(front_reply()["message"]["content"])["front"]
        return {**response, "message": {**response["message"], "content": json.dumps(packet, ensure_ascii=False)}}
    except (KeyError, TypeError, ValueError):
        return response


def send_with_a_usable_reading(self: Any, args: Any, call: Any, caller_options: Any, model: Any, style: Any) -> Any:
    """``_send_local``, with a reading the fake answered as a classifier made usable."""
    if call_kind(call.get("format")) != "front":
        return _SEND(self, args, call, caller_options, model, style)
    try:
        return usable(_SEND(self, args, call, caller_options, model, style))
    except AssertionError:
        return front_reply()  # a fake that refuses every call (none scripted): here the reading names nobody, usable


def twin_of(original: type[unittest.TestCase], names: tuple[str, ...]) -> type[unittest.TestCase]:
    """``original`` with only ``names`` left to run, flag on and every reading usable."""
    hidden = dict.fromkeys(name for name in dir(original) if name.startswith("test"))
    for name in names:
        hidden.pop(name)

    def set_up(self: Any) -> None:
        self.enterContext(patch.dict(os.environ, {front_proposal.FLAG: "1"}))
        self.enterContext(patch.object(front_reading, "usable_twin", True))
        self.enterContext(patch.object(AuthenticatedOllamaAdapter, "_send_local", send_with_a_usable_reading))
        watch = RouteWatch(self)
        self.addCleanup(lambda: self.assertEqual(watch.fell_back(), [], f"a reading failed or came back unusable: {watch.routes}"))
        original.setUp(self)

    members = {**hidden, "setUp": set_up, "__module__": __name__}
    return type(f"{original.__name__}UsableReading", (original,), members)


def twins() -> dict[str, type[unittest.TestCase]]:
    """Every twin class, named by its module and class so no two share a name."""
    made = {}
    for module, classes in TWINS.items():
        loaded = importlib.import_module(module)
        for class_name, names in classes.items():
            name = f"{module.rpartition('.')[2]}__{class_name}"
            made[name] = twin_of(getattr(loaded, class_name), names)
    return made


class PersonReadingClient(campaign_api.CapturingConversationContextClient):
    """The conversation test's fake, its front reading naming the person talked to (plain talk, as a model reads it)."""

    person_id = "npc_marek_atomic_conversation"

    def chat(self, *args: Any, **kwargs: Any) -> Any:
        """Answer the reading; every other call is the test's own fake's."""
        if call_kind(kwargs.get("format")) != "front":
            return super().chat(*args, **kwargs)
        self.chat_calls = self.chat_calls + 1
        self.kinds.append("front")
        return front_reply({"kind": "speak_to", "person_id": self.person_id})


def speech_for_intent(*kinds: str) -> list[str]:
    """``with_reading`` for a line the reading sends to the person: the speech call stands where ``intent`` did."""
    return front_reading.with_reading(*("speech" if kind == "intent" else kind for kind in kinds))


def named_twins() -> dict[str, type[unittest.TestCase]]:
    """The twin of the conversation save-failure test, its reading naming the person talked to."""
    test = "test_npc_conversation_save_failure_rolls_back_and_receipt_replay_skips_model"
    base = twin_of(campaign_api.CampaignApiTests, (test,))

    def set_up(self: Any) -> None:
        self.enterContext(patch.object(campaign_api, "CapturingConversationContextClient", PersonReadingClient))
        self.enterContext(patch.object(campaign_api, "read_first", speech_for_intent))
        base.setUp(self)

    members = {"setUp": set_up, "__module__": __name__}
    return {"NpcConversationSaveFailureUsableReading": type("NpcConversationSaveFailureUsableReading", (base,), members)}


globals().update(twins())
globals().update(named_twins())
