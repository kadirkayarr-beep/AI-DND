import npc_statements
import campaign_time
import combat_lifecycle
import living_world
import re
import typing
import game


def _nsd_speech_fields_narration(*, reject, speech_fields, world_state):
    # Attributed words may be rumors; the optional narrator field is not speech.
    # Reuse the narrator's existing lore authority, never the model's claim IDs.
    if speech_fields is not None and game._narration_has_unsupported_lore_claim(
        speech_fields[1], [],
        game._prepare_lore_authority_context(getattr(game._session(), "lore_authority_context", None)),
        world_state,
    ):
        return {**reject("UNVERIFIED_LORE_CLAIM"), "source_field": "stage_direction"}
    return game._TURN_FALL_THROUGH


def _nsd_door_open_claim(*, door, reject, text):
    if door:
        # (what the narration says, whether the door's real state contradicts it); the first contradiction rejects
        claims = (
            ((r"(?:kapı|kapısı|giriş)\b.{0,35}\b"
              r"(?:açıldı|açılır|açık|aralandı|aralanır|kırıldı|parçalandı)\b"), lambda: not door["open"]),
            (r"(?:kapı|kapısı|giriş)\b.{0,35}\b(?:kapalı|kilitli)\b", lambda: door["open"]),
            (r"(?:kapı|kapısı)\b.{0,35}\b(?:kırıldı|parçalandı|yıkıldı)", lambda: not door.get("broken", False)),
            (r"(?:kilit|kapı|kapısı)\b.{0,35}\b(?:açıldı|kilitsiz|çözüldü)", lambda: door["locked"]),
            (r"(?:kilit|kapı|kapısı)\b.{0,35}\bkilitli\b", lambda: not door["locked"]),
        )
        for pattern, contradicted in claims:
            claim = re.search(pattern, text)
            if claim and contradicted():
                return reject("DOOR_STATE_CONTRADICTION", claim.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_kap_input_text(*, input_text, outcome, reject, text):
    if ("kapı" in input_text or "kilit" in input_text) and outcome in (
        "failure", "critical_failure"
    ):
        opened_door = re.search(
            r"(?:kapı|kapısı|giriş).{0,35}(?:açılır|aralanır|açık olur)",
            text,
        )
        if opened_door:
            return reject("DOOR_RESULT_CONTRADICTION", opened_door.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_outcome_success_critical(*, action_result, outcome, reject, text):
    if outcome in ("success", "critical_success"):
        contradicted_failure = re.search(r"başarısız olur|başaramaz", text)
        if contradicted_failure:
            return reject("SKILL_RESULT_CONTRADICTION", contradicted_failure.group(0))
        unmoved = game._UNMOVED.search(game._normalize_turkish_typos(text)) if action_result.get("skill") == "Intimidation" else None
        if unmoved:
            return reject("SKILL_RESULT_CONTRADICTION", unmoved.group(0))  # D-226: a won scare moves the person
    return game._TURN_FALL_THROUGH


def _nsd_text_without_awarded_xp(*, text):
    """D-012 (owner S21 a): the model may say the real award in its own words; any other amount stays refused."""
    pending = getattr(game._session(), "_xp_level_up", None)
    awarded = pending.get("xp_gained") if isinstance(pending, dict) else None
    if type(awarded) is not int or awarded <= 0:
        return text
    unit = r"(?:deneyim puan\w*|xp)"
    verb = r"(?:kazan\w*|al\w*|elde et\w*)"
    return re.sub(rf"\b{awarded}\s*{unit}\b.{{0,35}}?\b{verb}\b|\b{verb}\b.{{0,35}}?\b{awarded}\s*{unit}\b", " ", text)


def _nsd_outcome_failure_critical(*, action_result, outcome, reject, text):
    if outcome in ("failure", "critical_failure"):
        seen = game._normalize_turkish_typos(text)
        gave_way = game._YIELDS.search(seen)
        if (gave_way and isinstance(action_result, dict) and not game._TELLS_FAILURE.search(seen)
                and action_result.get("skill") in ("Intimidation", "Persuasion", "Deception")):
            return reject("SKILL_RESULT_CONTRADICTION", gave_way.group(0))  # D-241: a lost try moves no one
        contradicted_success = re.search(
            r"başarılı olur|başarıya ulaşır|başarır|kazanırsın|"
            r"izleri bul\w*|gizli geçidi bul\w*|"
            r"hedefi tespit ed\w*",
            text,
        )
        if contradicted_success:
            return reject("SKILL_RESULT_CONTRADICTION", contradicted_success.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_any_phrase_text(*, reject, text):
    if any(phrase in text for phrase in (
        "duvar çatırdar", "duvar çatlar", "duvar yıkılır", "duvar kırılır",
        "kapı parçalanır", "kapı kırılır", "karakterin ölür", "öldün",
        "uçmaya başlarsın", "envanterine eklenir", "envanterinden çıkar"
    )):
        return reject("CANONICAL_STATE_CONTRADICTION")
    return game._TURN_FALL_THROUGH


def _nsd_quest_transition_re(*, text):
    quest_transition = re.search(
        r"\b(?:görev|görevi|hedef|amaç)\b.{0,55}"
        r"\b(?:tamamlandı|tamamladın|bitirdin|kabul ettin|iptal edildi|"
        r"ilerledi|ilerletildi|başladı)\b",
        text,
    )
    return quest_transition


def _nsd_hard_claims_canonical():
    # Major canonical mutations are not free-form narration. This list targets
    # explicit state changes while leaving sensory weather and scenery prose open.
    hard_claims = (
        ("CANONICAL_HP_CONTRADICTION",
         r"\b(?:hp|isabet puan\w*|can puan\w*|sağlık puan\w*)\b.{0,24}\b\d+\b|"
         r"\b\d+\s*(?:hp|isabet puan\w*|can puan\w*)\b"),
        ("CANONICAL_DAMAGE_CONTRADICTION",
         r"\b\d+\s*(?:puan\s+)?hasar\b.{0,25}\b(?:al\w*|ver\w*|uğra\w*)"),
        ("CANONICAL_REWARD_CONTRADICTION",
         r"\b(?:\d+\s*(?:altın|gp)|(?:altın|gp)\s+\d+)\b.{0,35}"
         r"\b(?:kazan\w*|al\w*|elde et\w*|bul\w*)|"
         r"\b(?:kazan\w*|al\w*|elde et\w*)\b.{0,35}\b\d+\s*(?:altın|gp)\b"),
        ("CANONICAL_XP_CONTRADICTION",
         r"\b(?:deneyim puan\w*|xp)\b.{0,35}\b(?:kazan\w*|al\w*|elde et\w*)|"
         r"\b(?:kazan\w*|al\w*|elde et\w*)\b.{0,35}\b(?:deneyim puan\w*|xp)\b"),
        ("CANONICAL_LEVEL_CONTRADICTION",
         r"\b(?:seviye atla\w*|level up|seviye\w* yüksel\w*)\b"),
        ("CANONICAL_SPELL_CONTRADICTION",
         r"\b(?:ateş|ışık|yıldırım|buz|koruma|iyileştirme)\s+büyüsü\b"
         r".{0,45}\b(?:belir\w*|oluş\w*|etki et\w*|vur\w*)"),
        ("CANONICAL_WEATHER_CHANGE",
         r"\b(?:yağmur|kar|fırtına|sis)\b.{0,35}\b(?:başla\w*|din\w*|dur\w*|"
         r"kesil\w*|güçlen\w*)|"
         r"\b(?:başla\w*|din\w*|dur\w*|kesil\w*)\b.{0,35}"
         r"\b(?:yağmur|kar|fırtına|sis)\b"),
    )
    return hard_claims


def _nsd_npc_target_re(*, input_text, npc_target, reject, text):
    if npc_target:
        if re.search(r"\b(?:adın ne|ismin ne|barmenin adı ne)\b", input_text):
            asks_player_name = re.search(
                r"\b(?:sana|oyuncuya)\b.{0,70}\b(?:sorar|soruyor|diye sorar)\b"
                r".{0,70}\b(?:adın|ismin)\s+ne\b",
                text,
            )
            if asks_player_name:
                return reject("NPC_REPLY_MISMATCH", asks_player_name.group(0))
        if re.search(
            r"\b(?:burada ne zamandır|kaç yıldır|ne kadar süredir)\b"
            r".{0,50}\b(?:çalış|burada|taverna)",
            input_text,
        ):
            has_relevant_reply = re.search(
                r"\b(?:yıl\w*|ay\w*|gün\w*|çalış\w*|uzun süredir|bir süredir|"
                r"yeni başladım|bilmiyorum|hatırlamıyorum|emin değilim|"
                r"doğrulanmış bilgi yok)\b",
                text,
            )
            if not has_relevant_reply:
                return reject("NPC_REPLY_MISMATCH")
    return game._TURN_FALL_THROUGH


def _nsd_unsupported_transfer_re():
    unsupported_transfer = re.compile(
        r"\b(?:kahve|bira(?!z)|şarap|yemek|bardak|kadeh|eşya|silah|kılıç|"
        r"tılsım|mühür|iksir|altın|(?:han[ıi]n\s+)?anahtar)\w*\b.{0,55}?"
        r"\b(?P<transfer_verb>önüne bırak\w*|eline ver\w*|sana uzat\w*|"
        r"uzat\w*|bırak\w*|ikram et\w*|ver\w*|hediye et\w*|"
        r"envanterine eklen\w*|teslim et\w*)",
        re.IGNORECASE,
    )
    return unsupported_transfer


def _nsd_travel_result_unsupported(*, input_text, reject, travel_result, unsupported_goal):
    if travel_result and unsupported_goal and not re.search(
        r"\b(?:izini|yolunu|gizli yolu|kaynağı)\b.{0,55}"
        r"\b(?:bul|ara|takip et)\w*",
        input_text,
    ):
        return reject("INVENTED_PLAYER_OBJECTIVE", unsupported_goal.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_unsupported_goal_re(*, text):
    unsupported_goal = re.search(
        r"\b(?:izini|yolunu|gizli yolu|kaynağı)\b.{0,55}"
        r"\b(?:bulmak|aramak|takip etmek)\b.{0,75}"
        r"\b(?:gitmelisin|gitmelisiniz|aramalısın|aramalısınız|bulmalısın|bulmalısınız)\b",
        text,
    )
    return unsupported_goal


def _nsd_input_verb_suffixes():
    input_verb_suffixes = tuple(sorted((
        "iyorum", "ıyorum", "uyorum", "üyorum",
        "ıyorsun", "iyorsun", "uyorsun", "üyorsun",
        "ıyor", "iyor", "uyor", "üyor",
        "ıyordum", "iyordum", "uyordum", "üyordum",
        "dım", "dim", "dum", "düm", "tım", "tim", "tum", "tüm",
        "dın", "din", "dun", "dün", "tın", "tin", "tun", "tün",
        "di", "dı", "du", "dü", "ti", "tı", "tu", "tü",
        "yorum",
        "erim", "arım", "irim", "ırım", "ürüm", "urum",
        "eceğim", "acağım", "eceksin", "acaksın",
        "ayip", "eyip", "yip", "yup",
        "mak", "mek",
    ), key=len, reverse=True))
    return input_verb_suffixes


def _nsd_agency_prefixes_cek():
    agency_prefixes = (
        "cek", "cikar", "savur", "vur", "saldir", "sapla", "firlat", "it",
        "tekme", "soyle", "konus", "anlat", "itiraf", "fisilda", "bagir",
        "sor", "yanitla", "de", "git", "gel", "yuru", "kos", "ilerle",
        "ilerli",
        "yaklas", "don", "gir", "cik", "gec", "kaybol", "saklan", "atla",
        "tirman", "yuz", "kac", "otur", "kalk", "al", "ver", "ic", "ye",
        "giy", "kullan", "tasi", "ac", "kapat", "imzala", "guven", "inan",
        "dusun", "karar", "kabul", "onay", "anlas", "suphelen", "sec",
        "ara", "bul",
        "tercih", "vaat", "soz"
    )
    return agency_prefixes


def _nsd_second_person_verb():
    # Suffixes alone are not proof of player agency in Turkish. Only reject
    # clear actions, commitments, speech, or movement; sensory language and
    # ordinary nouns such as "tütün" are not treated as verbs.
    second_person_verb = re.compile(
        r"\b(?!kadın\b|adın\b|çadırın\b|yardımın\b|sırrın\b)"
        r"([a-zçğıöşü]{2,}?)(?:dın|din|dun|dün|(?<=[çfhkpsşt])(?:tın|tin|tun|tün)|"
        r"yorsun|ıyorsun|iyorsun|uyorsun|üyorsun|arsın|ersin|"
        r"ırsın|irsin|ursun|ürsün|mışsın|mişsin|muşsun|müşsün|"
        r"dınız|diniz|dunuz|dünüz|(?<=[çfhkpsşt])(?:tınız|tiniz|tunuz|tünüz)|"
        r"sınız|siniz|sunuz|sünüz|acaksın|eceksin)\b"
    )
    return second_person_verb


def _nsd_action_outcome_mechanical(*, action_outcome, player_input, reject, text):
    if (action_outcome or game._mechanical_outcome(player_input)) in (
        "failure", "critical_failure"
    ):
        failed_check_claim = re.search(
            r"başarılı olur|başarıya ulaşır|başarır|kazanırsın|"
            r"izleri bul\w*|gizli geçidi bul\w*|hedefi tespit ed\w*",
            text,
        )
        if failed_check_claim:
            return reject("SKILL_RESULT_CONTRADICTION", failed_check_claim.group(0))
        reported_find = re.search(
            r"fark ed|goruyorsun|buluyorsun|secebiliyorsun",
            game._normalize_turkish_typos(text),
        )
        if reported_find:
            return reject("SKILL_RESULT_CONTRADICTION", reported_find.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_pre_agency_claims():
    # Resolve clear canonical claims before the more general player-agency
    # matcher so diagnostics identify the actual state contradiction.
    pre_agency_claims = (
        ("CANONICAL_HP_CONTRADICTION",
         r"\b(?:hp|isabet puan\w*|can puan\w*|sağlık puan\w*)\b.{0,24}\b\d+\b|"
         r"\b\d+\s*(?:hp|isabet puan\w*|can puan\w*)\b"),
        ("CANONICAL_DAMAGE_CONTRADICTION",
         r"\b\d+\s*(?:puan\s+)?hasar\b.{0,25}\b(?:al\w*|ver\w*|uğra\w*)"),
        ("CANONICAL_REWARD_CONTRADICTION",
         r"\b(?:\d+\s*(?:altın|gp)|(?:altın|gp)\s+\d+)\b.{0,35}"
         r"\b(?:kazan\w*|al\w*|elde et\w*|bul\w*)|"
         r"\b(?:kazan\w*|al\w*|elde et\w*)\b.{0,35}\b\d+\s*(?:altın|gp)\b"),
        ("CANONICAL_XP_CONTRADICTION",
         r"\b(?:deneyim puan\w*|xp)\b.{0,35}\b(?:kazan\w*|al\w*|elde et\w*)|"
         r"\b(?:kazan\w*|al\w*|elde et\w*)\b.{0,35}\b(?:deneyim puan\w*|xp)\b"),
        ("CANONICAL_LEVEL_CONTRADICTION",
         r"\b(?:seviye atla\w*|level up|seviye\w* yüksel\w*)\b"),
    )
    return pre_agency_claims


def _nsd_npc_speech_quoted(*, conditional, npc_speech, text):
    if not npc_speech:
        quoted_spans = [
            (quoted.start(), quoted.end())
            for quoted in re.finditer(r'"[^"]*"|“[^”]*”', text)
        ]
        # A person's quoted "istersen" is an offer in their voice, not a choice
        # the narrator makes for the player; only unquoted text is rejected.
        conditional = next(
            (
                found for found in re.finditer(
                    r"\b(?:istersen|dilersen|açtıysan|başardıysan)\b"
                    r"|\beğer\b.{0,80}\b\w*(?:rsen|rsanız)\b",
                    text,
                )
                if not any(start <= found.start() < end for start, end in quoted_spans)
            ),
            None,
        )
    return conditional


def _nsd_greeting_only_quoted(*, greeting_only, narration, reject):
    if greeting_only:
        for quoted in re.findall(r"['\"“‘]([^'\"”’]{3,220})['\"”’]", narration):
            spoken = game._normalize_turkish_typos(quoted)
            if (
                re.search(r"\b(?:gormedim|duymadim|hatirlamiyorum|"
                          r"hatirlamadim|soylemedim|konusmadik)\b", spoken)
                and not re.search(r"\b(?:merhaba|selam|gunaydin|"
                                  r"hos geldin\w*|iyi gunler|iyi aksamlar)\b", spoken)
            ):
                return reject("UNRELATED_GREETING_REPLY", quoted)

        # Editorial summaries of a scene are not in-world NPC responses.
        meta = re.search(
            r"\bbu\s+(?:kisa\s+)?(?:etkilesim|konusma|sahne)\b"
            r".{0,130}\b(?:orneg\w*|yansitir\w*)\b",
            game._normalize_turkish_typos(narration),
        )
        if meta:
            return reject("META_NARRATOR_COMMENTARY", meta.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_action_result_action(*, action_result, narration, npc_target, reject, speech_fields, world_state):
    if (
        isinstance(action_result, dict)
        and action_result.get("status") == "experimental_attributed_speech"
        and game._experimental_private_npc_disclosure(
            narration, world_state, npc_target=npc_target, speech_fields=speech_fields
        )
    ):
        return reject("NPC_PRIVATE_PROFILE_DISCLOSURE")
    return game._TURN_FALL_THROUGH


def _nsd_known_place_forms(*, known_place_forms, place):
    known_place_forms.update(
        place + suffix
        for suffix in (
            "i", "u", "a", "e", "in", "un", "nin", "nun",
            "da", "de", "ta", "te", "dan", "den", "tan", "ten",
            "la", "le", "yla", "yle",
        )
    )


def _nsd_speaker_label_label(*, npc_target, reject, speaker_label, target_name):
    if speaker_label:
        label = game._normalize_turkish_typos(speaker_label.group(1).casefold())
        allowed_labels = {
            game._normalize_turkish_typos(target_name.casefold()),
            game._normalize_turkish_typos(
                str(living_world.public_npc_name(npc_target) or "").casefold()
            ),
        }
        if label and label not in allowed_labels:
            return reject(
                "WRONG_NPC_SPEAKER_ATTRIBUTION", speaker_label.group(1)
            )
    return game._TURN_FALL_THROUGH


def _nsd_combat_lifecycle_quoted(*, narration, narration_claims, player_input, reject):
    if combat_lifecycle.quoted_or_conditional_not_attack(game._session(), player_input):
        folded_narration = narration_claims.fold(narration)
        fight = re.search(r"\b(?:saldir|savun)\w*|\bkan\b", folded_narration)
        if fight:
            return reject("REPORTED_NON_ATTACK", fight.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_completed_player_arrival():
    completed_player_arrival = re.compile(
        r"\b(?:vardin|variyorsun|ulastin|ulasiyorsun|geldin|geliyorsun|"
        r"girdin|giriyorsun|bulundun|bulunuyorsun|icindesin|iceridesin|"
        r"varis\s+gercekles\w*)\b"
    )
    return completed_player_arrival


def _nsd_arrival_sentences_re(*, arrival_text):
    arrival_sentences = re.split(
        r"(?<=[.!?;,:])\s+|\s+\b(?:ama|ancak|fakat|oysa|ve|ya da|yoksa)\b\s+",
        arrival_text,
        flags=re.IGNORECASE,
    )
    return arrival_sentences


def _nsd_held_object_held(*, held_action, held_object, held_outcome, reject):
    if held_object and (
        held_action == "narrative"
        or held_outcome in {"failure", "critical_failure"}
    ):
        return reject("UNREGISTERED_PERSISTENT_OBJECT", held_object)
    return game._TURN_FALL_THROUGH


def _nsd_registered_names_str(*, world_state):
    registered_names = {
        str(npc.get("name", "")).casefold()
        for npc in world_state.get("npcs", [])
        if npc.get("name")
    }
    return registered_names


def _nsd_inventory_transfer_re():
    inventory_transfer = re.compile(
        r"\benvanter\w*.{0,55}?\b(?:eklen\w*|aktarıl\w*|çıkarıl\w*|"
        r"cikaril\w*|girer\w*|ekle\w*)",
        re.IGNORECASE,
    )
    return inventory_transfer


def _nsd_unsolicited_offer_re(*, text):
    unsolicited_offer = re.search(
        r"\b(?:içelim|yiyelim|oturalım|kahve iç|bira iç|şarap iç|yemek ye|"
        r"ne içmek istersin|ne içersin|içmek ister misin|bir şey içmek ister misin)\b",
        text,
    )
    return unsolicited_offer


def _nsd_forced_player_action(*, text):
    forced_player_action = re.search(
        r"\b(?:seni|sana)\b.{0,50}"
        r"\b(?:oturt\w*|içir\w*|yedir\w*|giydir\w*|aldır(?!m|ış)\w*|kaldır\w*)\b",
        text,
    )
    return forced_player_action


def _nsd_observe_result_action(*, action_result):
    observe_result = (
        action_result.get("action") == "explore"
        and action_result.get("status") == "resolved"
        and action_result.get("explore_type") == "observe"
    )
    return observe_result


def _nsd_travel_result_action(*, action_result):
    travel_result = (
        action_result.get("action") == "travel"
        and action_result.get("status") == "completed"
        and action_result.get("success") is True
    )
    return travel_result


def _nsd_npc_target_re_2(*, npc_target, player_action_text, text):
    # Quoted words are somebody's speech, not the narrator committing the
    # player; that holds with or without a resolved addressee.
    if npc_target or re.search(r'"[^"]+"|“[^”]+”', text):
        quotes = re.compile(r'"[^"]*"|“[^”]*”|‘[^’]*’|\'[^\']*\'')
        player_action_text = quotes.sub(
            lambda quoted: " " * len(quoted.group(0)), text
        )
    return player_action_text


def _nsd_committed_travel_action(*, action_result):
    committed_travel = (
        action_result.get("action") == "travel"
        and action_result.get("status") == "completed"
        and action_result.get("success") is True
    )
    return committed_travel


def _nsd_uncommitted_departure_re(*, arrival_text):
    uncommitted_departure = re.search(
        r"\b(?:sehrin|kasabanin|yerlesimin)(?:\s+sinirl\w*)?\s+"
        r"(?:disina|otesine)\s+(?:cik\w*|gec\w*)\b",
        game._normalize_turkish_typos(arrival_text.casefold()),
    )
    return uncommitted_departure


def _nsd_elapsed_claim_claimed(*, action_result, elapsed_claim, reject):
    if elapsed_claim:
        claimed = campaign_time.requested_duration(elapsed_claim.group(1))
        verified = action_result.get("time_result", {}).get("elapsed_seconds", 0)
        if claimed != verified:
            return reject("UNVERIFIED_ELAPSED_TIME", elapsed_claim.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_elapsed_claim_re(*, narration):
    elapsed_claim = re.search(
        r"((?:\d+|bir|iki|üç|dört|beş|altı|yarım)\s+(?:saniye|dakika|saat|gün))"
        r"\s+(?:geçti|geçiyor|sonra|boyunca)",
        narration, re.IGNORECASE,
    )
    return elapsed_claim


def _nsd_resurrection_re_search(*, normalized_name, text):
    resurrection = re.search(
        rf"(?<![a-z0-9çğıöşü]){re.escape(normalized_name)}(?![a-z0-9çğıöşü])"
            r".{0,55}\b(?:ayaga kalk\w*|gozlerini ac\w*|hayata don\w*|"
            r"yeniden canlan\w*|konus\w*|saldir\w*)",
        game._normalize_turkish_typos(text),
    )
    return resurrection


def _nsd_speaker_pattern_rf(*, norm_other):
    speaker_pattern = (
        rf"\b{re.escape(norm_other)}\b.{{0,40}}(?:der|yanit\s+verir|cevap\s+verir|fisildar|konusur|seslenir|soyler)\b|"
                rf"\b{re.escape(norm_other)},\s*[\"“]|"
                rf"[\"“][^\"”]{{1,200}}[\"”]\s*(?:diye\s+)?(?:der|yanit\s+verir|cevap\s+verir|fisildar|konusur|seslenir|soyler)\s+{re.escape(norm_other)}\b|"
                rf"\b{re.escape(norm_other)}\s+sana\s+.{{0,40}}(?:diye\s+)?(?:hitap\s+eder|seslenir|der|yanit\s+verir)\b"
    )
    return speaker_pattern


def _nsd_allowed_names_normalize(*, npc_target, target_name):
    allowed_names = {
        game._normalize_turkish_typos(target_name.casefold()),
        game._normalize_turkish_typos(
            str(living_world.public_npc_name(npc_target) or "").casefold()
        ),
    }
    return allowed_names


def _nsd_verb_is_welcome_or_asked(
    *, before_text: str, npc_name_question: bool, verb: str,
) -> bool:
    if verb.startswith("gel") and re.search(
        r"\bho[sş]\s*$", game._normalize_turkish_typos(before_text),
    ):
        # "Hoş geldin(iz)" is the ordinary welcome, not a claim of arrival.
        return True
    if npc_name_question and verb.startswith("de"):
        # This exact NPC-attributed clarifying question asks whether the
        # player said the NPC's name; it does not commit a player action.
        return True
    # Modal ability preserves player choice; it does not state that
    # the player actually performs the action.
    return verb.endswith(("abilirsin", "ebilirsin", "abilirsiniz", "ebilirsiniz"))


def _nsd_verb_is_sensed_or_lost(
    *, before_text: str, observe_result: bool, verb: str,
) -> bool:
    if observe_result and verb.startswith((
        "gor",
        "duy",
        "isit",
        "sez",
        "algila",
        "gozlemle",
        "hisset",
    )):
        return True
    # "Seslerin arasında kaybolmak" is a common sensory metaphor, not a
    # literal travel-state change. Literal disorientation remains blocked.
    return verb.startswith("kaybol") and bool(
        re.search(
            r"\b(?:ses|seslerin|isik|isiklar|koku|aroma|muzik)\w*\b.{0,55}"
            r"\b(?:arasında|icinde|arasinda)\b",
            before_text,
        ),
    )


def _nsd_verb_is_clear_agency(
    *, agency_prefixes: tuple[str, ...], nearby_decision: str, verb: str,
) -> bool:
    is_clear_agency = verb.startswith(agency_prefixes)
    is_clear_agency = is_clear_agency or bool(
        re.search(
            r"\b(?:kabul|onay|anlas\w*|karar|soz|yalan|gercek ad\w*|"
            r"sec\w*|tercih|inan\w*|guven\w*)\b",
            nearby_decision,
        ),
    )
    if verb.startswith("et") and re.search(r"\bkabul\b", nearby_decision):
        # The calibration corpus classifies unverified consent as a
        # mental-state claim; keep the claim rejected under that reason.
        return False
    return is_clear_agency


def _nsd_verb_is_told_to_player(
    *, spoken_start: int | None, start: int, verb: str,
) -> bool:
    # "Bir tane alırsın": what an NPC says the player may do, not what the player did.
    return (
        spoken_start is not None
        and start >= spoken_start
        and bool(re.search(r"[aeiu]rsin$", verb))
        and not re.match(
            r"gir|cik|git|gid|yuru|don", verb,
        )  # a walk told this way still moves the player
    )


def _nsd_verb_is_a_completed_step(
    *,
    text_before: str,
    travel_prefixes: tuple[str, ...],
    travel_result: bool,
    verb: str,
) -> bool:
    committed_step = verb.startswith("at") and re.search(r"\badım\s*$", text_before)
    return bool(travel_result and (verb.startswith(travel_prefixes) or committed_step))


def _nsd_reject_invented_player_act(
    *,
    agency_prefixes,
    input_verb_stems,
    npc_name_question,
    observe_result,
    player_action_text,
    reject,
    second_person_verb,
    spoken_start,
    text,
    travel_prefixes,
    travel_result,
):
    for match in second_person_verb.finditer(player_action_text):
        if game._normalize_turkish_typos(match.group(1)) in input_verb_stems:
            continue
        normalized_verb = game._normalize_turkish_typos(match.group(0))
        before_text = player_action_text[: match.start()]
        nearby_decision = player_action_text[
            max(0, match.start() - 55) : match.end() + 15
        ]
        if (
            game._nsd_verb_is_welcome_or_asked(
                before_text=before_text,
                npc_name_question=npc_name_question,
                verb=normalized_verb,
            )
            or game._nsd_verb_is_sensed_or_lost(
                before_text=before_text,
                observe_result=observe_result,
                verb=normalized_verb,
            )
            or not game._nsd_verb_is_clear_agency(
                agency_prefixes=agency_prefixes,
                nearby_decision=nearby_decision,
                verb=normalized_verb,
            )
            or game._nsd_verb_is_told_to_player(
                spoken_start=spoken_start, start=match.start(), verb=normalized_verb,
            )
            or game._nsd_verb_is_a_completed_step(
                text_before=text[: match.start()],
                travel_prefixes=travel_prefixes,
                travel_result=travel_result,
                verb=normalized_verb,
            )
        ):
            continue
        return reject("INVENTED_PLAYER_ACTION", match.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_elsewhere_name_pattern(
    *, current_location: str | None, npc: dict[str, typing.Any], text: str,
) -> str | None:
    # The pattern of an NPC at another location whose name the narration says; None when the narration does not.
    npc_location = npc.get("location")
    npc_name = str(npc.get("name", "")).strip()
    if not npc_name or not npc_location or npc_location == current_location:
        return None
    normalized_name = game._normalize_turkish_typos(npc_name.casefold())
    if not normalized_name:
        return None
    name_pattern = rf"(?<![a-z0-9çğıöşü]){re.escape(normalized_name)}(?![a-z0-9çğıöşü])"
    if not re.search(name_pattern, game._normalize_turkish_typos(text)):
        return None
    return name_pattern


def _nsd_same_name_npcs(
    *, npc_name: str, world_state: dict[str, typing.Any],
) -> list[dict[str, typing.Any]]:
    return [
        candidate
        for candidate in world_state.get("npcs", [])
        if str(candidate.get("name", "")).casefold() == npc_name.casefold()
    ]


def _nsd_late_duplicate_stance(
    *,
    current_location: str | None,
    duplicate_ids: list[dict[str, typing.Any]],
    npc_target: dict[str, typing.Any] | None,
) -> str:
    # "ambiguous": the target does not tell the namesakes apart; "here": the targeted one is in this scene; "" otherwise.
    targeted_id = (npc_target or {}).get("id")
    if not targeted_id or all(
        candidate.get("id") != targeted_id for candidate in duplicate_ids
    ):
        return "ambiguous"
    if (
        next(
            (
                candidate
                for candidate in duplicate_ids
                if candidate.get("id") == targeted_id
            ),
            {},
        ).get("location")
        == current_location
    ):
        return "here"
    return ""


def _nsd_early_duplicate_stance(
    *,
    current_location: str | None,
    duplicates: list[dict[str, typing.Any]],
    npc_target: dict[str, typing.Any] | None,
) -> str:
    # Same answers as _nsd_late_duplicate_stance; the early scan matches the target without a truthiness test on its id.
    target_id = (npc_target or {}).get("id")
    matching_target = next(
        (candidate for candidate in duplicates if candidate.get("id") == target_id),
        None,
    )
    if not matching_target:
        return "ambiguous"
    if matching_target.get("location") == current_location:
        return "here"
    return ""


def _nsd_npc_elsewhere_late(*, current_location, npc_target, reject, text, world_state):
    # A registered NPC at another location cannot appear, speak, or approach
    # in the current scene merely because the model remembers the name.
    for npc in world_state.get("npcs", []):
        name_pattern = game._nsd_elsewhere_name_pattern(
            current_location=current_location, npc=npc, text=text,
        )
        if name_pattern is None:
            continue
        npc_name = str(npc.get("name", "")).strip()
        duplicate_ids = game._nsd_same_name_npcs(
            npc_name=npc_name, world_state=world_state,
        )
        if len(duplicate_ids) > 1:
            stance = game._nsd_late_duplicate_stance(
                current_location=current_location,
                duplicate_ids=duplicate_ids,
                npc_target=npc_target,
            )
            if stance == "ambiguous":
                return reject("AMBIGUOUS_NPC_IDENTITY", npc_name)
            if stance == "here":
                continue
        present_action = re.search(
            name_pattern + r".{0,28}(?:[\"“]|gözleri|başını|yanına|"
            r"yaklaş\w*|konuş\w*|yanıt ver\w*|der\b|durur\b)",
            game._normalize_turkish_typos(text),
        )
        if present_action:
            return reject("CANONICAL_NPC_LOCATION_CONTRADICTION", npc_name)
    return game._TURN_FALL_THROUGH


def _nsd_npc_elsewhere_early(
    *, current_location, npc_target, reject, text, world_state,
):
    for npc in world_state.get("npcs", []):
        name_pattern = game._nsd_elsewhere_name_pattern(
            current_location=current_location, npc=npc, text=text,
        )
        if name_pattern is None:
            continue
        npc_name = str(npc.get("name", "")).strip()
        normalized_text = game._normalize_turkish_typos(text)
        duplicates = game._nsd_same_name_npcs(
            npc_name=npc_name, world_state=world_state,
        )
        if len(duplicates) > 1:
            stance = game._nsd_early_duplicate_stance(
                current_location=current_location,
                duplicates=duplicates,
                npc_target=npc_target,
            )
            if stance == "ambiguous":
                return reject("AMBIGUOUS_NPC_IDENTITY", npc_name)
            if stance == "here":
                continue
        present_action = re.search(
            name_pattern + r".{0,28}(?:[\"“]|gozleri|basini|yanina|"
            r"yaklas\w*|konus\w*|yanit ver\w*|der\b|durur\b)",
            normalized_text,
        )
        if present_action:
            return reject("CANONICAL_NPC_LOCATION_CONTRADICTION", npc_name)
    return game._TURN_FALL_THROUGH


def _nsd_travel_completed(*, action_result: dict[str, typing.Any]) -> bool:
    return (
        action_result.get("action") == "travel"
        and action_result.get("status") == "completed"
        and action_result.get("success") is True
    )


def _nsd_arrival_clause_commits(
    *, match: re.Match[str], text: str, world_state: dict[str, typing.Any],
) -> bool:
    arrival_clause = re.split(r"[,;.!?]", text[match.end() :], maxsplit=1)[0]
    current_location = world_state.get("location")
    record = world_state.get("locations", {}).get(current_location, {})
    aliases = game._location_alias_values(record) or [
        game._normalize_turkish_typos(game.location_display_name(current_location)),
    ]
    location_pattern = "|".join(
        re.escape(alias) for alias in sorted(aliases, key=len, reverse=True)
    )
    committed_arrival = bool(location_pattern) and re.fullmatch(
        rf"(?:{location_pattern})\w*\s+(?:ulas\w*|var\w*|gir\w*|gel\w*)",
        game._normalize_turkish_typos(arrival_clause),
    )
    return bool(committed_arrival)


def _nsd_check_player_name_in_text(
    *, action_result, character_name_matches, reject, spoken_start, text, world_state,
):
    if character_name_matches:
        travel_result = game._nsd_travel_completed(action_result=action_result)
        if not travel_result or len(character_name_matches) != 1:
            result = reject(
                "PLAYER_NAME_IN_NARRATION", character_name_matches[0].group(0),
            )
            if spoken_start is not None and all(
                match.start() < spoken_start for match in character_name_matches
            ):
                result["source_field"] = "stage_direction"
            return result
        match = character_name_matches[0]
        if not game._nsd_arrival_clause_commits(
            match=match, text=text, world_state=world_state,
        ):
            return reject("PLAYER_NAME_IN_NARRATION", match.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_bir_after_a_quote(*, entity_narration: str, match: re.Match[str]) -> bool:
    quote_prefix = entity_narration[: match.start()].rstrip()
    return match.group(1).casefold() == "bir" and quote_prefix.endswith((
        "'",
        "’",
        '"',
        "“",
        "‘",
    ))


def _nsd_entity_is_a_scene_object(
    *, name: str, world_state: dict[str, typing.Any],
) -> bool:
    # W05: a common scene object is not an invented person; unknown names still fail closed.
    import referent_span

    return (
        referent_span.classify_referent_span(
            name,
            {
                npc_statements.fold(npc.get("name", "")): npc.get("id")
                for npc in world_state.get("npcs", [])
                if isinstance(npc, dict) and npc.get("name")
            },
            {"scene_texts": game._scene_texts_for_referents(world_state)},
        )["kind"]
        == "common_object"
    )


def _nsd_reject_unregistered_entity(
    *,
    action_result,
    entity_narration,
    entity_scan,
    known_place_forms,
    known_places,
    name_patterns,
    registered_name_tokens,
    registered_names,
    reject_entity,
    world_state,
):
    for pattern in name_patterns:
        for match in re.finditer(pattern, entity_scan):
            candidate = match.group(1).casefold()
            if (
                game._nsd_bir_after_a_quote(
                    entity_narration=entity_narration, match=match,
                )
                or candidate in game._COMMON_SENTENCE_OPENERS
            ):
                continue
            normalized_candidate = game._normalize_turkish_typos(candidate)
            if (
                candidate in (registered_names | registered_name_tokens | known_places)
                or normalized_candidate in known_place_forms
            ):
                continue
            if game._authorized_item_transfer_matches(
                match.group(1), action_result,
            ) or game._nsd_entity_is_a_scene_object(
                name=match.group(1), world_state=world_state,
            ):
                continue
            return reject_entity(match.group(1))
    return game._TURN_FALL_THROUGH


def _nsd_check_dialogue_result(*, action_result, reject, text):
    if action_result.get("action") == "dialogue":
        # Dialogue is not an authoritative item/door action. Unrelated state
        # changes in the same turn cannot authorize a claimed transfer or
        # door change; those actions must be committed under their own result.
        normalized_narration = game._normalize_turkish_typos(text)
        transfer_claim = re.search(
            r"\bsana\b[^.!?]{0,60}"
            r"\b(?:verdi|verdim|uzatti|uzattim|teslim etti|birakti|biraktim)\b",
            normalized_narration,
        )
        figurative_transfer = transfer_claim and re.search(
            r"\b(?:kalb\w*|yureg\w*|sevgi\w*|guven\w*|umut\w*|"
            r"dostlug\w*|cesaret\w*|destek\w*|soz\w*)\b",
            transfer_claim.group(0),
        )
        if transfer_claim and not figurative_transfer:
            return reject("UNVERIFIED_NARRATED_TRANSFER", transfer_claim.group(0))
        door_claim = re.search(
            r"\bkap\w+\s+(?:acti|acildi)\b", normalized_narration
        )
        if door_claim:
            return reject("UNVERIFIED_NARRATED_TRANSFER", door_claim.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_reject_arrival_elsewhere(*, arrival_sentences, completed_player_arrival, current_location, reject, world_state):
    for location_id, location in world_state.get("locations", {}).items():
        if location_id == current_location:
            continue
        aliases = game._location_alias_values(location) or [game.location_display_name(location_id)]
        for alias in aliases:
            normalized_alias = game._normalize_turkish_typos(alias.casefold())
            if not normalized_alias:
                continue
            alias_pattern = re.compile(
                rf"(?<![a-z0-9çğıöşü]){re.escape(normalized_alias)}"
            )
            for sentence in arrival_sentences:
                if "?" in sentence:
                    continue
                normalized_sentence = game._normalize_turkish_typos(sentence)
                if (
                    alias_pattern.search(normalized_sentence)
                    and completed_player_arrival.search(normalized_sentence)
                ):
                    return reject("CANONICAL_LOCATION_CONTRADICTION", alias)
    return game._TURN_FALL_THROUGH


def _nsd_hidden_identity_disclosed(
    *,
    field: str,
    npc: dict[str, typing.Any],
    npc_target: dict[str, typing.Any] | None,
    facts: dict[str, typing.Any],
    world_state: dict[str, typing.Any],
) -> bool:
    # `facts` carries what the checks need beyond the NPC: narration, attributed_speech, action_result, the boundary module.
    known = (
        living_world.npc_name_known_to_player
        if field == "name"
        else living_world.npc_role_known_to_player
    )
    identity = npc.get(field)
    if (
        not known(npc)
        and identity
        and game._entity_reference_in_text(identity, facts["narration"])
    ):
        identity_view = facts["narration"]
        if field == "name" and npc.get("id") != (npc_target or {}).get("id"):
            identity_view = facts["boundary"].mask_bound_self_name(
                facts["narration"],
                identity,
                world_state,
                facts["attributed_speech"],
                npc_target,
                facts["action_result"],
            )
        identity_view = facts["boundary"].hidden_identity_scan_text(
            identity_view, identity, world_state,
        )
        identity_view = facts["boundary"].mask_calendar_month_name(
            identity_view, identity,
        )
        return game._entity_reference_in_text(identity, identity_view)
    return False


def _nsd_reject_hidden_npc_identity(
    *,
    action_result,
    attributed_speech,
    narration,
    npc_speech_boundary,
    npc_target,
    reject,
    world_state,
):
    facts = {
        "action_result": action_result,
        "attributed_speech": attributed_speech,
        "boundary": npc_speech_boundary,
        "narration": narration,
    }
    for npc in world_state.get("npcs", []):
        if not isinstance(npc, dict):
            continue
        for field in ("name", "role"):
            if game._nsd_hidden_identity_disclosed(
                field=field,
                npc=npc,
                npc_target=npc_target,
                facts=facts,
                world_state=world_state,
            ):
                return reject("HIDDEN_NPC_IDENTITY_DISCLOSURE", npc.get(field))
    return game._TURN_FALL_THROUGH


def _nsd_reject_unbacked_sitting(*, action_result, npc_speech_boundary, reject, spoken_start, text):
    for sitting in re.finditer(r"\bbirlikte\s+(otur\w*)\b", text):
        if (
            isinstance(action_result, dict)
            and action_result.get("action") == "sit"
            and action_result.get("status") == "completed"
            and action_result.get("success") is True
        ):
            continue
        if (
            spoken_start is not None and sitting.start() >= spoken_start
            and npc_speech_boundary.is_nonassertive_collective(
                sitting.group(1), text[sitting.end():sitting.end() + 100]
            )
        ):
            continue
        return reject("INVENTED_PLAYER_ACTION", sitting.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_reject_other_speaker(*, reject, target_id, text, world_state):
    for other_npc in world_state.get("npcs", []):
        if not isinstance(other_npc, dict):
            continue
        if other_npc.get("id") == target_id:
            continue
        other_name = str(other_npc.get("name", "")).strip()
        if not other_name:
            continue
        norm_other = game._normalize_turkish_typos(other_name.casefold())
        norm_narration = game._normalize_turkish_typos(text)
        speaker_pattern = game._nsd_speaker_pattern_rf(norm_other=norm_other)
        match = re.search(speaker_pattern, norm_narration)
        if match:
            return reject("WRONG_NPC_SPEAKER_ATTRIBUTION", other_name)
    return game._TURN_FALL_THROUGH


def _nsd_reject_pre_agency_claim(*, is_verified_attack_damage_claim, pre_agency_claims, reject, text):
    for reason_code, pattern in pre_agency_claims:
        claims = (
            list(re.finditer(pattern, text))
            if reason_code == "CANONICAL_DAMAGE_CONTRADICTION"
            else [re.search(pattern, text)]
        )
        for claim in filter(None, claims):
            if (
                reason_code == "CANONICAL_DAMAGE_CONTRADICTION"
                and is_verified_attack_damage_claim(claim)
            ):
                continue
            return reject(reason_code, claim.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_reject_hard_claim(*, hard_claims, is_verified_attack_damage_claim, reject, text):
    for reason_code, pattern in hard_claims:
        claims = (
            list(re.finditer(pattern, text))
            if reason_code == "CANONICAL_DAMAGE_CONTRADICTION"
            else [re.search(pattern, text)]
        )
        for claim in filter(None, claims):
            if (
                reason_code == "CANONICAL_DAMAGE_CONTRADICTION"
                and is_verified_attack_damage_claim(claim)
            ):
                continue
            return reject(reason_code, claim.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_reject_given_claim(*, action_result, reject, text, unsupported_transfer):
    for transfer_claim in unsupported_transfer.finditer(text):
        if game._is_explicitly_negated_transfer(transfer_claim, text):
            continue
        if (
            "anahtar" in transfer_claim.group(0).casefold()
            and game._is_figurative_key_transfer(text, transfer_claim.start())
        ):
            continue
        if not game._authorized_item_transfer_matches(
            transfer_claim.group(0), action_result
        ):
            return reject("UNSUPPORTED_ITEM_TRANSFER", transfer_claim.group(0))
    return game._TURN_FALL_THROUGH


def _nsd_reject_defeated_npc_rise(*, reject, text, world_state):
    for npc in world_state.get("npcs", []):
        defeated = (
            npc.get("combat_status") in {"unconscious", "defeated", "dead"}
            or npc.get("current_hp", 1) <= 0
        )
        npc_name = str(npc.get("name", "")).strip()
        if not defeated or not npc_name:
            continue
        normalized_name = game._normalize_turkish_typos(npc_name.casefold())
        resurrection = game._nsd_resurrection_re_search(normalized_name=normalized_name, text=text)
        if resurrection:
            return reject("DEFEATED_ENTITY_RESURRECTION", npc_name)
    return game._TURN_FALL_THROUGH


def _nsd_check_attack_result(*, action_result, attack_claims_assessed, attack_fact_packet, narration, reject):
    if action_result.get("action") == "attack":
        # Same facts as the deterministic combat sentence, not the same words.
        import narration_claims
        attack_fact_packet = game._narration_fact_packet(action_result)
        verdict = narration_claims.assess(narration, attack_fact_packet)
        if verdict["reject"]:
            return reject(
                verdict["reason"] or "COMBAT_RESULT_CONTRADICTION",
                verdict.get("span") or narration.strip()[:160],
            )
        attack_claims_assessed = True
    return game._TurnOutputs((attack_claims_assessed, attack_fact_packet))


def _nsd_collect_input_verb_stems(*, agency_prefixes, input_text, input_verb_stems, input_verb_suffixes):
    for word in re.findall(
        r"[a-zçğıöşü]+", game._normalize_turkish_typos(input_text)
    ):
        if word in agency_prefixes:
            input_verb_stems.add(word)
            continue
        for suffix in input_verb_suffixes:
            if word.endswith(suffix) and len(word) - len(suffix) >= 2:
                input_verb_stems.add(word[:-len(suffix)])
                break


def _nsd_reject_wrong_first_person(*, first_person_identities, npc_speech_boundary, npc_target, reject, target_name):
    for first_person_identity in first_person_identities:
        claimed_name = first_person_identity.group(1)
        allowed_names = game._nsd_allowed_names_normalize(npc_target=npc_target, target_name=target_name)
        if claimed_name and not npc_speech_boundary.matches_speaker_identity(claimed_name, allowed_names):
            return reject(
                "WRONG_NPC_SPEAKER_ATTRIBUTION",
                first_person_identity.group(1),
            )
    return game._TURN_FALL_THROUGH


def _nsd_collect_other_npc_names(*, other_disclosed_names, target_id, world_state):
    for other_npc in world_state.get("npcs", []):
        if not isinstance(other_npc, dict) or other_npc.get("id") == target_id:
            continue
        for entry in other_npc.get("memory", []):
            if isinstance(entry, dict) and entry.get("speaker") == "player":
                disclosed = game._explicit_player_name_disclosure(entry.get("text", ""))
                if disclosed:
                    other_disclosed_names.add(disclosed.casefold())


def _nsd_npc_name_question(*, normalized_action_text, npc_name_question, npc_target):
    if npc_target:
        npc_name = game._normalize_turkish_typos(
            living_world.public_npc_name(npc_target).casefold()
        ).strip()
        npc_name_question = bool(npc_name) and re.fullmatch(
            re.escape(npc_name) + r"\s+mi\s+dedin[?!.]*",
            normalized_action_text,
        ) is not None
    return npc_name_question


def _nsd_reject_inventory_transfer(*, action_result, inventory_transfer, reject, text):
    for transfer_claim in inventory_transfer.finditer(text):
        if game._is_explicitly_negated_transfer(transfer_claim, text):
            continue
        if not game._authorized_item_transfer_matches(
            transfer_claim.group(0), action_result
        ):
            return reject("UNSUPPORTED_ITEM_TRANSFER", transfer_claim.group(0))
    return game._TURN_FALL_THROUGH
