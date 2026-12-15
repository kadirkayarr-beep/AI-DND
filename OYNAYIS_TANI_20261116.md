# Play diagnosis: D-249 + D-250 play on main 9f3fe9fa (2026-11-16)

Read-only root-cause pass. No repo file, game folder or DB was changed. Code read at `C:\Users\Kadir\Desktop\AI-DND-oynayis` (9f3fe9fa).
`graphify-out/graph.json` does not exist in that folder, so the code was read directly (grep + targeted reads).

## Evidence used

- Campaign `243386c7-a5b3-45c3-bdbb-8e4329b3df89` ("Borin Yoldefteri", created 18:53:31Z, last played 19:11:40Z), read from `%LOCALAPPDATA%\AI-DND\local-play.sqlite3` with `mode=ro`: `payload_json` (world_state: `heard_rumours`, `locations`, `npcs`, `npc_speech_log`, `interaction_adventure_v1`, `scene_state`), `campaign_history` + `campaign_history_sources` (per-row narration source).
- `route-log.jsonl` + `route-log.usage.jsonl` rows from 18:54 to 19:11 (one row per dispatched line; route, owner, status, model calls, speech checks).
- `AI_DND_SPEECH_DEBUG` was not set (no env reference in the start scripts), so the model's raw speech JSON for rejected turns is **not recoverable**. Anything that depends on what the model actually wrote before a Python replacement is marked unverified.

### Turn map (route log joined to the transcript)

| turn | player line (short) | route / owner / status | calls | speech checks | history source |
|---|---|---|---|---|---|
| 1 | ulak, Phandalin yolu | front:talk_around / dialogue / unverified | 1 | - | deterministic_fallback |
| 2 | Neverwinter'dan çıkıp Phandalin | front:go_to / grounded_action / completed | 2 | - | (arrival) Pervuka |
| 3 | kervancıya selam … han, dükkân …? | front:speak_to / **shop_inquiry** / answered_from_campaign_state | 1 | - | deterministic_system |
| 4 | Yakında hangi kasaba var? | skipped:typed / dialogue / experimental_attributed_speech | 1 | finalize_changed, **safety:INVENTED_PLAYER_MENTAL_STATE** | deterministic_fallback |
| 5 | kervan durağından ayrılıp en yakın kasabaya | front:go_to / **travel / not_now** | 1 | - | - |
| 6 | En yakın kasabaya gidiyorum | front:go_to / grounded_action / completed | 2 | - | (arrival) Yezmol |
| 7 | Yolu takip ederek meydana | **fallback:invalid** / everyday_action / resolved | 1 | - | - |
| 8 | Kasabaya git | **fallback:invalid** / travel / failed | 2 | - | deterministic_fallback |
| 9 | oduncuya: kasaba, yerler | skipped:typed / dialogue / speech | 1 | spoken_trimmed, finalize_changed, safety:UNREGISTERED_PERSISTENT_OBJECT (repaired) | qwen |
| 10 | Pervuka'ya gidiyorum | front:go_to / grounded_action / completed | 2 (haiku+gemini) | - | (return arrival, 1 sentence) |
| 11 | (undone) + İznula nasıl bir yer | skipped:typed / dialogue | 1 + 1 | - | qwen |
| 12 | İznula'ya gidiyorum | front:go_to / grounded_action | 2 | - | arrival |
| 13 | kâhyaya: yerler, dertler | speech | 2 | - | qwen |
| 14 | kâhya: mahzen söylentisi | speech | 1 | spoken_trimmed | qwen (model wrote "bilmem") |
| 15 | (undone) + Feroval'e gidiyorum | front:go_to x2 | 2 + 2 | - | arrival |
| 16 | rahibe: Beyaz Kavanoz | skipped:typed / **query** / speech | 2 | spoken_trimmed, finalize_changed, safety:INVENTED_PLAYER_ACTION (repaired) | qwen |
| 17 | rahip: mahzen söylentisi | skipped:typed / dialogue / speech | 1 | finalize_changed, **safety:UNREGISTERED_PERSISTENT_OBJECT** | deterministic_fallback |
| 18 | Beyaz Kavanoz'a gidiyorum | front:go_to | 2 | - | arrival |
| 19 | satıcıya: yerler, söylenti | skipped:typed / query / speech | 1 | finalize_changed, safety:HIDDEN_NPC_IDENTITY_DISCLOSURE (repaired) | qwen |
| 20 | Adım Borin …; Pomşuna'da kimler? | skipped:typed / dialogue / **player_name_disclosed** | **0** | - | python_memory_response |
| 21 | Pomşuna'da kimler … ne biliyorsun? | skipped:typed / **interaction / answered** | 2 | - | deterministic_system |
| 22 | Pomşuna'ya gidiyorum | front:go_to | 2 | - | arrival |
| 23 | çavuşa: "Satıcı, …" | skipped:typed / **shop_inquiry** | **0** | - | deterministic_system |
| 24 | "Çavuş, …" | skipped:typed / dialogue / **invalid_target** | 1 | - | deterministic_system |
| 25 | Bir nöbetçi çavuşa soruyorum | speech | 2 | - | qwen |
| 26 | İznula'ya gidiyorum | front:go_to | 2 | - | return arrival |

### World facts from the save

- `heard_rumours` (4 rows): rumour_001 "İznula Konağı" said_by npc_006 (oduncu) turn 9; rumour_002 "Feroval Tapınağı" npc_001 (kervancı) turn 11; rumour_003 "Beyaz Kavanoz Baharatçısı" npc_007 (kâhya) turn 13; rumour_004 "Pomşuna Karakolu" npc_010 (çavuş) turn 25. **Every `text` is the bare name, no claim.** All `place_id`s point to places that already existed.
- location_001..004 (İznula, Feroval, Beyaz Kavanoz, Pomşuna) have `provenance: {"source": "world_thread"}`: they were seeded by world threads before anyone spoke. **No place has `rumoured` or `provenance.source == "npc_rumour"`.** The "place made from conversation" path never ran in this play.
- location_005 Pervuka Kervan Durağı (waystation, "Surların dışında…") and location_006 Yezmol Koruluğu (grove) both have `parent_location_id = fr:city:neverwinter`.
- `fr:city:neverwinter` has `description: ""` and no `town_portrait`.
- No location for Phandalin or any second settlement exists (locations: tavern, forest, castle, Neverwinter, location_001..008).
- The "ulak" is a scene referent (`scene_state…referents[scene_ref_0001]`, kind person, `promoted_npc_id: null`), not an NPC.
- `npc_speech_log.npc_009` (satıcı) has the turn-19 model line and the turn-20 intro line; the turn-21 "Hiç duymadım" is **not** in it. `interaction_adventure_v1.events` has a `statement_heard` event at turn 21 for npc_009, and `perspectives.npc_009` has 1 entry (the player's own claim, written after the answer).

---

## F1. Bare "bilmiyorum" (rahip, kervancı, kâhya)

1. **Which output:**
   - Rahip "Bilsem söylerdim, bilmiyorum." (turn 17) and kervancı "Kimse bana bir şey anlatmadı." (turn 4): **fixed Python lines**, `interaction_adventure._UNKNOWN_LINES`, chosen by `interaction_adventure.immersive_unknown`. History source `deterministic_fallback` for both.
   - Kâhya "Bildiğim tek şey tapınak çevresidir, orada ne konuşulur bilmem." (turn 14): **model text** (source qwen, only `spoken_trimmed`).
2. **Root cause (Python lines):** the model did answer, but the narration safety check rejected the speech: turn 4 `INVENTED_PLAYER_MENTAL_STATE`, turn 17 `UNREGISTERED_PERSISTENT_OBJECT` (`game._unregistered_persistent_object_claim`, a regex for "bir/eski <object> … <state>"). Path: `game._run_player_turn_internal` → `game.finalize_narration` → repair fails → `fallback_for_turn(npc_target=…)` → `game._fallback_for_action_result` → `game._fallback_narration` → `interaction_adventure.immersive_unknown`. This chain never calls `game._town_fallback` / `game._person_fallback`. The D-247 fix (b83abedf) put the town lead only on the `invalid_or_empty` branch of `_run_player_turn_internal` and in `_person_fallback`. After `finalize_narration`, the `stock_swapped` check (`game._is_stock`) does not catch it, because `immersive_unknown` lines are not marked as stock.
   - Evidence: route-log speech checks `finalize_changed` + `safety:…`, with no `invalid_or_empty` and no `python_town_lead`; history source `deterministic_fallback`.
   - What the model actually wrote is **unverified** (no speech debug trail). For turn 17 it was very likely an invented object or place in a "mahzen" rumour. That is what D-249 option B now invites, but the older persistent-object gate still kills it.
   - Kâhya: the model chose a half-unknown. The prompt allows it (D-248). Also, the heard rumours it could use were bare names (see X1).
   - **Why the test did not catch it:** `api/tests/test_npc_never_bare_unknown.py` makes the reply unusable only with `self.client.narration = ""`. That reaches only the `invalid_or_empty` branch. It never sends a speech that the safety check rejects, so the `finalize_narration` fallback path is untested. The same gap also covers F2 (the interaction "information" path) and the `world_updates/lore_claims/unsafe` branch in `_run_player_turn_internal` (it calls `immersive_unknown` directly).
3. **New or old:** older. It is a leftover of D-237/D-247, which the register marks "düzeltildi" (b83abedf); that fix was partial. D-249 did not add it, but it set "0 bare unknowns" as the goal (design 7.6). The lane also likely makes the gate fire more often (**unverified**).
4. **Fix direction:** for a dialogue turn whose speech ends in a `python_fallback` from the safety check, answer with `game._person_fallback` (job, then town lead, then unknown) instead of `_fallback_narration`. Better still, have the persistent-object gate cut only the offending sentence inside quoted speech. **Red test:** scripted speech "Eski mahzende kilitli bir sandık duruyor." to "Burada ilginç bir söylenti var mı?" → reply contains none of the `_BARE` lines and has a town lead.

## F2. Satıcı contradicts her own rumour

1. **Which output:** "Hiç duymadım öyle bir şey." is a **fixed Python line** (`interaction_adventure._UNKNOWN_LINES`, via `interaction_adventure.immersive_unknown`). Source `deterministic_system`, 2 model calls (an interaction proposal reading, not speech).
2. **Root cause:**
   - (a) **Routing.** The line contains "ne biliyorsun". `interaction_adventure.hint` matches that with its keyword regex and returns `"information"`. `game._run_player_turn_internal` then asks the model for an interaction proposal and calls `interaction_adventure.resolve`. For `operation == "information"`, `resolve` answers only from `interaction_adventure.perspective(world, npc)` evidence entries. npc_009 had none, so it returned `immersive_unknown` with status **"answered"**. That status is final. The guard that sends a person who already spoke back to their own voice (`_has_spoken_to_player`) only runs on `proposal_rejected`. `perspective` never reads `npc_speech_log`, `heard_rumours` or `town_knowledge`.
     - Evidence: route `interaction answered`; an `interaction_adventure_v1` `statement_heard` event at turn 21; nothing for turn 21 in `npc_speech_log`.
   - (b) **Her mention was not recorded.** No `heard_rumours` row has `said_by == npc_009`. If her turn-19 `mentions` had been Pomşuna Karakolu, `heard_rumours.said_in` would match it ("Pomşuna Karakolu'nda" passes the word-edge rule), and rumour_004 would carry npc_009 at turn 19. Instead it carries npc_010 at turn 25. So her mention was either İznula Konağı, or `kind: none`, or absent (**unverified which**). If it was İznula, `heard_rumours.record_mention` matched the existing rumour_001 by name and returned it without adding her as a speaker (X2).
   - (c) Even when recorded, the rumour holds no claim. Every heard rumour about an existing place is the bare name (X1), so "çizelgeden bir isim silinmiş" was never stored anywhere a later turn reads.
   - **Was it fed back to her?** Not on turn 21: that turn never reached the speech path. On a speech turn, her own earlier line is in `npc_speech_log` (recent exchanges), but not in `heard_rumours`.
3. **New or old:** (a) is older (the `interaction_adventure` keyword hint and information resolver predate D-249). (b) and (c) are new in D-249: `heard_rumours.record_mention` (d97c5014, 7105e8d4). The design 7.1 promise "söyleyen kişi her zaman bilir" is not met.
4. **Fix direction:** when an `information` resolve finds no evidence and the NPC has spoken to the player, answer in person (speech path), as is already done for `proposal_rejected`. In `record_mention`, add the speaker to an existing rumour and keep the claim (X1). **Red test:** NPC speech names "Pomşuna Karakolu" with an about; next line "… ne biliyorsun?" to the same NPC → reply is not in `_UNKNOWN_LINES`, and `heard_rumours` holds her id plus the claim text.

## F3. Arrival length 7-9 sentences (cap 6 first, 4 return)

1. **Which output:** model text plus fixed Python lines.
2. **Root cause:** the cap is applied only to the model's part, in `arrival_narration._shaped` (`limit = 6 if first else 4`; the prompt `arrival_narration.RULES` says the same). Python then adds lines around it:
   - prefix "Dışarı, <parent> sokaklarına çıkıyorsun." (`grounded_action._arrive_front`, whenever you go from one local place to another);
   - door "… kolunu çevirip açıyorsun." (`grounded_action._enter`);
   - `presence_line` "<who> burada. <activity>", 2 sentences, added in `arrival_narration.narrate` when the model did not name the person;
   - `facts_line` from `local_places.arrival_parts`: "Daha içeri açılan ağır bir kapı var…" (inner room), `local_issue`, `bold_acts` marks, `fallen.scene_line`;
   - job news or door notice (`game._with_job_news` → `world_threads.arrival_line` → `town_knowledge.notice_at`, "Kapıya bir kâğıt çivilenmiş: …").

   Counts:

   | arrival | model sentences | Python additions | total |
   |---|---|---|---|
   | Feroval (kept) | 4 | prefix + local_issue + notice | 7 |
   | Beyaz Kavanoz | 3 | prefix + presence (2) + local_issue | 7 (the owner may have counted 8) |
   | Pomşuna | 5 | prefix + inner room + local_issue | 8 |
   | Feroval (undone) | 0 | whole **Python fallback** | 9 |

   The undone Feroval text was the uncapped `scene["fallback"]` from `local_places.arrival_parts`: "karşına çıkıyor ve içeri adım atıyorsun" + description + time line + feature + presence (2) + local_issue + notice. The fallback is never capped. Why the model reply was dropped there is **unverified**: `last_arrival_narration` is not persisted.
3. **New or old:** the 6/4 cap is new (D-250, d918bce3; before it was 4/3). The Python add-ons are older (prefix 19505503, 2026-11-02; arrival_parts facts older). D-250 measured only the model part, and its test `test_first_visit_keeps_six_sentences_return_keeps_four` pins only `_shaped`. No register row covers the total.
4. **Fix direction:** count the Python lines first and give the model only `cap − python_lines` (minimum 2), or cap the joined text. Cap the Python fallback the same way. **Red test:** first arrival at a local place with an inner room, a local_issue, a notice and an unnamed resident, coming from another local place, with a 6-sentence scripted model reply → total ≤ 6 sentences. The same test with the model failing → fallback ≤ 6.

## F4. "Bu çevrede … dükkân … yok" (twice) and "Çavuş adıyla tanıdığın biri görünmüyor"

1. **Which output:** fixed Python lines, both in `game._run_player_turn_internal`:
   - "Bu çevrede şu an görünür bir dükkân ya da dükkâncı yok." — the `_shop_presence_question` branch;
   - `f"Burada {unresolved_address} adıyla tanıdığın biri görünmüyor."`.
2. **Root cause:**
   - **Shop line: keyword router, not model.** `game._shop_presence_question` = `_SHOP_ENTITY_QUERY_PATTERN` (regex …`d[uü]k?k[aâ]n`…`sat[iı]c[iı]`…) plus "?" anywhere in the line. Turn 3 matched "dükkân"; turn 23 matched "Satıcı," (the player was quoting the satıcı to the çavuş). The check runs before the speech path and ignores who is addressed. Turn 23 had 0 model calls.
   - **Printed twice:** turn 3 was read by the front model as `speak_to` with a rest part (`front_proposal.rest_in`). `game._the_rest_of_the_line` re-dispatches the rest as a "say" line to the same hearer. `shop_inquiry` is not in its excluded actions (`dialogue/query/lodging`). The rest also contained "dükkân" and "?", so it hit the same branch, and the two narrations were joined (`result["narration"] = f"{…} {line}"`). This is inferred from the code and the single route row; **not reproduced**.
   - **"Çavuş" line:** `local_dialogue.unresolved_named_address` takes a leading capitalised vocative ("Çavuş,"). It accepts it only if it equals the whole public name or the **whole role** ("Nöbetçi çavuş"), so "Çavuş" is treated as an unknown name → `invalid_target`.
3. **New or old:** all older. Shop regex 69e2d0e5 (2026-09-29); rest-of-line c6f5e745/9e8abfd5 (2026-11-02/10); vocative check f503d993 (2026-10-09). **No register row found** for any of the three (searched for dükkân, SHOP_ENTITY, hitap, unresolved_named; only unrelated D-084/D-207/D-229).
4. **Fix direction:**
   - Shop presence only when nobody here is addressed, or when the front reading says the line is about shops; a line said to a person goes to their speech.
   - Do not append a rest answer that equals the first one.
   - A vocative matches when it equals any word of a present NPC's role.
   - **Red tests:** (1) "Nöbetçi çavuşa soruyorum: Satıcı, … söyledi. Ne geldi başına?" with the çavuş present → no shop line, speech answered. (2) "Çavuş, …?" with role "Nöbetçi çavuş" present → speech to npc, not invalid_target. (3) A front speak_to with a rest that hits the same Python branch → narration has no repeated sentence.

## F5. Undo of a turn that created a heard place

1. **Which output:** "Son turu geri aldın." is a Python system line (`api/history_view.py`).
2. **Root cause / evidence:** in this play no place was ever created from conversation. All four heard names resolved to pre-existing world_thread places (`heard_rumours._exact_place`), so no record has `rumoured` or `provenance.source == "npc_rumour"`. The owner could not verify place removal because there was nothing to remove.
   - Code: undo restores a full deep copy taken before the turn (`api/main.py` `_capture_session` = `serialize_game_state()` + `GameSession._capture_runtime_snapshot()` with `copy.deepcopy(self.world_state)`), so `heard_rumours` and `locations` both roll back. Test `api/tests/test_heard_rumours_turn.py::test_undo_removes_rumour_and_place` pins it.
   - The undone kervancı turn 11 named Feroval. After the redo, rumour_002 (turn 11, npc_001) exists. The DB cannot tell whether the undo removed the first copy, because the redo would have matched the same name either way. **Unverified in play; correct by code and test.**
3. **New or old:** new (D-249), covered by the test above and journey 96.
4. **Fix direction:** no code fix shown to be needed. To prove it in play, the next session needs an NPC to name a place that does not exist yet. **Red test:** already exists; add a journey step where a speech `mentions` a new name, then undo → `locations` and `heard_rumours` back to the previous state.

## E1. Ulak: impersonal "söylentiler belirsiz" line

1. **Which output:** fixed Python line `game._UNVERIFIED_LORE_RESPONSE`, returned by `game._unverified_lore_response` from the `lore_gate` branch of `game._run_player_turn_internal` (status `unverified`, `UNVERIFIED_LORE_CLAIM`).
2. **Root cause:** the ulak exists only as a scene referent from the opening narration ("Bir ulak kapının önünde…", `promoted_npc_id: null`). The front reading was `talk_around` (nobody listed). Promotion of the deferred referent is skipped for a world-subject question (`not world_subject_question` in `_run_player_turn_internal`). "Phandalin" is not in world state, so the lore gate fired with `npc_target = None`, and the narrator line was used. Why the gate's "someone here answers" re-route (`_people_speak_for_themselves` / `_conversation_npcs`) did not pick a person is **unverified**.
3. **New or old:** older. No register row found for "a scene referent person cannot be addressed".
4. **Fix direction:** a person named in the scene's referents is promoted when addressed, even for a world question; that person answers in their own voice. **Red test:** opening referent "ulak"; "Kapıdaki ulağa yaklaşıyorum. Phandalin'e yol nasıl?" → an NPC is promoted and speaks; no `_UNVERIFIED_LORE_RESPONSE`.

## E4. "Kervan durağından ayrılıp en yakın kasabaya gidiyorum" → kervancı warns, no travel

1. **Which output:** fixed Python line `grounded_action._ROAD_ON[2]` ("{who} elini kaldırıyor. “Erzaksız…”"), from `grounded_action.road_goes_on`, status `not_now`.
2. **Root cause:** by design (43d6195c, 2026-11-02): the first time a player walks on from an outdoors place with a resident, the resident warns once (`record["road_warned"] = True`), and the next try walks on (turn 6 reached Yezmol Koruluğu via `PLACE_KINDS["waystation"]["road_on"] = "grove"`). The player's real goal (another town, Phandalin) does not exist in the world: the road is waystation → grove → dead end (`_ROAD_ON_ALONE`).
3. **New or old:** older. Not D-301: D-301 is about "X'a gidiyorum" getting a Python arrival line instead of the narrator. No register row found for "no second settlement / inter-town travel".
4. **Fix direction:** product decision (Kadir): either add a real next settlement on the road, or make the warning say where the road leads. Smallest step: drop the warn-once gate when the player has already said the destination twice. **Red test:** depends on the decision.

## E5. "Yolu takip ederek kasabanın meydanına gidiyorum" → "izini kaybediyorsun"

1. **Which output:** fixed Python line, `everyday_actions.resolve` (`kind == "follow"`, no person found).
2. **Root cause:** the front model's reply failed `front_proposal.validate` (route `fallback:invalid`; likely a go_to to a place that is not listed, since there is no "meydan" at a grove; **unverified**). The old chain then used the keyword classifier `everyday_actions.classify`, whose `_FOLLOW` regex matches "takip", so "follow the road" became "follow a person".
3. **New or old:** older (`_FOLLOW` 68459ab0, 2026-10-22). No register row found.
4. **Fix direction:** when the front reading was a go_to that failed validation, answer as a walk with no such place here (or offer the listed exits). Do not fall through to the keyword follow. (The project rule bans new keyword lists, so do not patch the regex.) **Red test:** at Yezmol, "Yolu takip ederek kasabanın meydanına gidiyorum." with a front reply go_to to an unlisted id → no follow line.

## E6. "Kasabaya git" → "Birkaç sokak dolaşıyorsun ama oraya çıkan yolu bulamıyorsun"

1. **Which output:** fixed Python line, `game._fallback_for_action_result` (travel, status not completed).
2. **Root cause:** front `fallback:invalid`, then the old travel resolver found no location for "kasaba" (none exists besides Neverwinter, which is the parent and not seen as "a town on the road"). The fallback text says "sokak" (streets) while the player stands at a grove outside the walls.
3. **New or old:** older. Same missing-settlement gap as E4.
4. **Fix direction:** same decision as E4. Also, the travel-failed line should not mention streets at an outdoors place (use the place kind). **Red test:** at an outdoors local place, a failed travel line does not contain "sokak".

## E7. "Dışarı, Neverwinter sokaklarına çıkıyorsun" on the way from the out-of-walls caravan stop; was the place written under the wrong settlement?

1. **Which output:** fixed Python prefix, `grounded_action._arrive_front`.
2. **Root cause:** **the place was not misfiled.** İznula Konağı (location_001) was a world_thread place under Neverwinter from the start. The oduncu's mention only linked to it (rumour_001.place_id = location_001; `settlement_of(Yezmol) = Neverwinter`, because Pervuka and Yezmol are themselves modeled as children of Neverwinter). The prefix is added whenever the target's parent is not `here` and not both places are `outdoors`. Pervuka (outdoors) → İznula (estate, indoor) adds "Dışarı, … sokaklarına". "Dışarı" is wrong when you are already outside the walls; it should read like "returning into the city".
3. **New or old:** older (19505503, 2026-11-02). No register row found.
4. **Fix direction:** when coming from an outdoors place, use a "back through the gate into <city>" prefix instead of "Dışarı". **Red test:** from a waystation to an estate → no "Dışarı," in the text.

## E9. Satıcı: player's name answered, question dropped ("Selam Borin!…")

1. **Which output:** fixed Python line, `local_dialogue.INTRODUCTION_REPLIES[9]` via `local_dialogue.introduction_reply`. Status `player_name_disclosed`, 0 model calls.
2. **Root cause:** the name-disclosure branch in `game._run_player_turn_internal` treats the line as "compound" only if `_npc_speech_enabled()` and `local_dialogue.has_multiple_dialogue_clauses`. `_npc_speech_enabled()` is true only with env `AI_DND_NPC_SPEECH=1` or the session flag `_experimental_npc_dialogue_enabled`. Neither is set anywhere outside tests (grep). So in real play every line with "Adım X" gets only the stock greeting, whatever else it asks.
3. **New or old:** older. No register row found.
4. **Fix direction:** drop the `_npc_speech_enabled()` condition, so a disclosure with more clauses goes to the speech path (name still remembered). **Red test:** with env unset, "Adım Borin; Pomşuna Karakolu'nda kimler var?" to a present NPC → the model speech is called, the name is stored, and the reply is not an `INTRODUCTION_REPLIES` line.

## E11. Return arrival at Pervuka was one sentence

1. **Which output:** **model text** (most likely). The Python return fallback for an outdoors place starts with "Yeniden surların dışındasın: …" (`local_places.arrival_parts`), and that was not shown. The route row has 2 calls (front + arrival). Away time ≈ 7200 s ≥ `AWAY_SECONDS` 1800, so `wants_model` was true.
2. **Root cause:** `arrival_narration._shaped` has only a maximum, no minimum. A return adds no facts (`facts_line` is only for a first visit), and `presence_line` is skipped because "Bir kervancı" is in the text. Whether `finalize_narration` cut sentences ("repaired") is **unverified**.
3. **New or old:** D-250 area (cap change), but the missing minimum is older.
4. **Fix direction:** if the shaped return text is under 2 sentences or does not name the place, prepend the Python `back` line. **Red test:** scripted 1-sentence return reply → the shown text names the place and has ≥ 2 sentences.

## Folded-in observations

- **E2:** shop line twice → F4.
- **E3:** "Satıcı" / "Çavuş" lines → F4.
- **E8:** Python lines around the capped model text → F3 (confirmed).
- **E10:** kâhya's half "bilmem" is model text → F1.

## Extra findings (not on the owner's list)

- **X1 (D-249, new): the claim of a heard rumour about an existing place is always lost.** `heard_rumours.record_mention` passes the name to `game.validate_location_proposal`, which returns `None` when the name already resolves (`if resolve_location_reference(name): return None`). Then `about = ""`, and the rumour text is just the name. Evidence: all 4 `heard_rumours.text` values are bare names. Other NPCs therefore "know" only "Pomşuna Karakolu", not what was said about it.
  - Fix: clean `about` without the duplicate-name check.
  - Red test: mention of an existing place with an about → rumour text contains the about.
- **X2 (D-249, new): a second speaker of the same name is not recorded.** The dedupe loop in `record_mention` returns the existing entry and never adds the new `said_by`. This breaks "the speaker always knows its own" (`town_rumours._heard`). Related to D-295 (trail vs place with the same name) but not the same.
  - Fix: keep a list of speakers.
  - Red test: two NPCs name the same place → both get it in `town_rumours.rumour_for`.
- **X3 (D-249 area): the start city has no town text.** `fr:city:neverwinter` has an empty `description` and no `town_portrait`. `game._keep_town_portrait` writes one only on a model arrival at the settlement itself, and the game starts inside it, so `town_knowledge` has no town line for any NPC ("Yakındaki kasabanın adı ne?"). D-303 covers the reverse case (a portrait written from a return line), not this one.

## Final table

| finding | model / python | root cause (file:function) | new in D-249/D-250? | covered by existing item? | fix size |
|---|---|---|---|---|---|
| F1 rahip/kervancı bare unknown | python | game.py:finalize_narration → _fallback_narration → interaction_adventure.immersive_unknown (safety-rejected speech skips _town_fallback) | no (D-247 partial fix) | D-237/D-247 marked fixed; this path is not covered | S |
| F1 kâhya "bilmem" | model | prompt (town_knowledge speech rules) + bare-name rumours (X1) | partly | D-248 | S |
| F1 test gap | - | api/tests/test_npc_never_bare_unknown.py only sets narration="" | no | no | S |
| F2 satıcı "Hiç duymadım" | python | interaction_adventure.hint ("ne biliyorsun") → interaction_adventure.resolve "information" with no evidence → immersive_unknown, status answered | no (routing); yes (X1/X2 rumour loss) | no | M |
| F3 arrival 7-9 sentences | model + python | arrival_narration._shaped caps the model part only; grounded_action._arrive_front prefix, local_places.arrival_parts facts/presence/fallback, game._with_job_news notice | cap: yes (D-250); add-ons: no | no | S-M |
| F4 shop line | python | game.py:_shop_presence_question (regex _SHOP_ENTITY_QUERY_PATTERN, keyword) in _run_player_turn_internal | no | no | S |
| F4 printed twice | python | game.py:_the_rest_of_the_line re-dispatches the rest; shop_inquiry not excluded (inferred, not reproduced) | no | no | S |
| F4 "Çavuş adıyla…" | python | local_dialogue.py:unresolved_named_address matches the whole role only | no | no | S |
| F5 undo of heard place | python | api/main.py:_capture_session full world deep copy; place-from-talk path never ran in play | yes | test_heard_rumours_turn, journey 96 | none (verify in play) |
| E1 ulak impersonal line | python | game.py:_unverified_lore_response via lore_gate; scene referent not promoted (world_subject_question) | no | no | M |
| E4 road warning, no town | python | grounded_action.py:road_goes_on (warn once); no second settlement exists | no | no (not D-301) | decision / L |
| E5 "takip" → follow | python | front_proposal.validate fails → everyday_actions.classify _FOLLOW keyword | no | no | S |
| E6 "yolu bulamıyorsun" | python | game.py:_fallback_for_action_result (travel failed); no town to go to | no | no | S (text) / L (towns) |
| E7 "Dışarı, Neverwinter sokaklarına" | python | grounded_action.py:_arrive_front prefix rule; place filed correctly | no | no | S |
| E9 name answered, question dropped | python | game.py:_run_player_turn_internal name branch gated by _npc_speech_enabled() (off in play) | no | no | S |
| E11 1-sentence return | model (likely) | arrival_narration._shaped: no minimum, no place anchor | partly (D-250) | no | S |
| X1 rumour claim lost | python | heard_rumours.py:record_mention uses validate_location_proposal (None for existing names) | yes | no | S |
| X2 second speaker not stored | python | heard_rumours.py:record_mention dedupe returns the existing entry | yes | near D-295 | S |
| X3 no start-city town text | python | game.py:_keep_town_portrait only on a model arrival at the settlement | yes (D-249 area) | near D-303 | S |

Unverified overall: the model's raw speech before each safety replacement (no debug trail), the exact turn-19 `mentions` value, why the undone Feroval arrival fell back, whether undo removed the first Feroval rumour in play, the exact rest substring on turn 3, and why the turn-1 lore gate did not re-route to a present person.
