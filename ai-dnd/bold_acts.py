"""What a free hand does when no other owner takes it: stealing and setting fires.

The dice and the state stay in Python and the attempt always happens: it can
fail, it can be seen, but it is never turned down. What people saw is kept in
one short ledger, so the next person who hears of it can act on it.
"""

from __future__ import annotations

import logging
import re
import shlex
from typing import TYPE_CHECKING, Any, Literal

import living_world
import tr_case
import relationships
import shop_trade
import turn_close

if TYPE_CHECKING:
    from collections.abc import Mapping

    from world_record_types import Deed, Fire

logger = logging.getLogger(__name__)

MAX_DEEDS = 24
_STEAL = re.compile(
    r"\b(?:asir\w*|yurut\w*|yagmal\w*|calacag\w*|kapip\b|kistir\w*|el at\w*|arakl\w*|"
    r"keserek al\w*|kesip al\w*|cekip al\w*|sessizce cek\w*|indirip\b.*\bsakl\w*|cal(?:iyorum|ip|ayim|dim))"
)
# D-094: an open try to steal, whatever the reading made of the line: a present, first-person, finished sentence that
# names something a person carries. Past ("çalıştım"), future, reported, quoted, somebody else's act, a plan, a wish
# that goes on ("... ama vazgeçiyorum") and every "çalmak" that is no theft (a whistle, a bell, a heart) never match.
_STEAL_TRY = re.compile(
    r"\b(?:kese\w*|cebi\w*|cep(?:te|ten|teki)?|cuzdan\w*|yuzu[kg]\w*|kolye\w*|bica[kg]\w*|hancer\w*|anahtar\w*|parasi\w*)\s+(?:\w+\s+){0,3}?"
    r"cal(?:maya\s+calisiyorum|may[ii]\s+deniyorum|mak\s+icin\s+(?:(?:\w+\s+){0,3}?zar\w*\s+ati(?:yorum|yorm)(?:\s+kimse\s+(?:gormesin|gormeden|fark\s+etmesin|duymasin|bakmasin))?|deniyorum"
    r"|yaklasiyorum|elimi\s+uzatiyorum))$"
)
# A wish or plan, a time or a condition, speech, a refusal, somebody else's purse or friend, an attack: not a try now.
_NOT_NOW = re.compile(
    r"\b(?:yarin|sonra|once|eger|degil|ama|ancak|yoksa|diyorum|soyluyorum|fisildiyorum|diye|keske|belki|sanki|ruya\w*|hayal\w*|diyelim|farz|varsay\w*|kesemi|cebimi|cuzdanimi|"
    r"keseni|arkadasim|dostum|ortagim|saldir\w*|vur\w*|oldur\w*|kilic\w*|bicakla\w*|hancerle\w*|bogazla\w*|tekmele\w*|yumrukla\w*|sapla\w*|des(?:ip|erek))\b|\b\w{2,}(?:unca|ince|inca|unce|sam|sem)\b"
)
# Any "...ip/-up/-arak/-erek" deed before the purse ("boğup", "yere serip", "kesip") makes it more than a pickpocket; a
# quiet approach does not.
_FIRST_DEED = re.compile(
    r"\b(?!(?:yaklasip|karisip|sokulup|carpip|itip|egilip|uzanip|yanasip|sinsip)\b)\w{2,}(?:ip|up|arak|erek)\b")
# The end of a line that is no try this turn: past ("çaldım", "çalıştım"), refused ("çalmıyorum"), future
# ("çalacağım"), wished ("çalsam"). A reading's steal or check is no theft on such a line.
_NOT_THIS_TURN_END = re.compile(r"(?:d[iu]m|t[iu]m|m[iu]yorum|acag[iu]m|ecegim|s[ae]m|[aeiu]r[iu]m)$")  # + "çalarım"
_PAST_OR_LATER = re.compile(r"\b(?:dun|yarin)\b")
# A steal the reading read on a line that is a pretence, a change of mind, a giving back or a refusal in the plain
# present ("çalmam", never "tamam").
_NOT_DONE = re.compile(r"\b(?:vazgec\w*|gibi\s+yapiyorum|geri\s+ver(?!m[ei]y)\w*)\b|\b(?!tamam\b)\w+m[ae]m$")
# What the reading's own steal deed may not ride on: a time or condition, a dream or supposition, speech, one's own
# or "your" purse. Unlike a word-found try, a sequence in the present ("dönünce", "sonra") is fine.
_DEED_NOT_NOW = re.compile(
    r"\b(?:yarin|eger|keske|belki|ruya\w*|hayal\w*|diyelim|farz|varsay\w*|diyorum|soyluyorum|fisildiyorum|once|"
    r"\w+m[ae]dan|kesemi|cebimi|cuzdanimi|keseni)\b"
    r"|\bdiye\s+(?:\w+\s+)?(?:bagir|seslen|fisild|soyl|sor)\w*")  # "kimse görmesin diye" is no speech
_ONLY_A_WISH = re.compile(r"\b(?:istiyorum|isterim|niyetim\w*|plan\w*|dusun\w*)\b")
# D-224: a line that only looks ("kesesi var mı diye inceliyorum") is never a theft unasked, whatever the reading says;
# a plain word of taking in the same line keeps it one ("bakıp çalıyorum", "kimse bakmazken alıyorum"). A look with no
# such word is asked first (``_looks_before_stealing``), so a word missing here costs one question, never coin.
_LOOKS = re.compile(
    r"\b(?:incel\w*|bak(?:iyorum|ip|arak|arken)|bakis\s+at\w*|kontrol\s+ed\w*|suzuyorum|gozden\s+gecir\w*|"
    r"goz\s+(?:at|gezdir)\w*|ar(?:iyor\w*|ayip|ayarak)|gozl(?:uyor\w*|eyip|eyerek)|izl(?:iyor\w*|eyip|eyerek)|"
    r"tart\w*|gozetl\w*|kollu\w*)")
# Taking words count only with a verb ending, so "altın", "çalışıyorum", "kapıdaki", "çekmece", "dalgın", "sokaktaki",
# "saklı", "uzanmış" and "yoklama" take nothing. After a root ending in a consonant ("al", "çal") and after a stem
# ending in a/e written without it ("sakl(a)", "yokl(a)"); "-ıver" and the spoken "-ıyom" too. "Çekip gidiyorum" leaves.
_AFTER_CONSONANT = r"(?:[iu]yor\w*|[iu]yom\w*|[iu]p|[ae]r[ae]k|m[ae]k\w*|m[ae]y[ae]\w*|[iu]ver\w*)"
_AFTER_VOWEL = r"(?:[iu]yor\w*|[iu]yom\w*|[ae]y[iu]p|[ae]y[ae]r[ae]k|[ae]m[ae]k\w*|[ae]m[ae]y[ae]\w*|[ae]y[iu]ver\w*)"
_TAKES = re.compile(
    r"\b(?:(?:al|cal|kap|dal|sok|kes|carp|uzan|kaldir|coz|siyir)" + _AFTER_CONSONANT + r"|cek" + _AFTER_CONSONANT
    + r"(?!\s+gi[dt])|(?:sakl|yokl|arakl|yagmal|tirtikl|avucl|yakal|kavr)" + _AFTER_VOWEL + r"|"
    r"asir\w*|yurut\w*|indir\w*|kistir\w*|daldir\w*|bosalt\w*|gotur\w*|hafiflet\w*|kopar\w*|"
    r"el(?:imi|ini|i)?\s+at\w*|el\s+koy\w*|ele\s+gecir\w*|(?:cebime|cebine|cebe|koynuma)\s+(?:at|koy)\w*)\b")
_NOT_A_TRY = re.compile(
    r"\b(?:zil|kapi|flut|ud|davul|gong|tokmak|sarki|keman|lavta|melodi|kopuz|saz|islik|gitar|ney|arp|turku|muzik|ezgi|"
    r"kaval|boru|alarm|kalp|dikkat)\w*\s+cal(?:mak|maya)"
)
# "Zili çalıyorum", "flüt çalıyorum" are not theft; nor (D-177) a line ending on "hırsızı yakalıyorum" or "çalıyorum diyorum".
_NOT_STOLEN = re.compile(
    r"\b(?:(?:zil|kapi|flut|ud|davul|gong|tokmak|sarki|keman|lavta|melodi|kopuz|saz)\w*|can[ia]?)\b"
    r".*\bcal(?:iyorum|ip)|\bhirsiz\w*\s+(?:yakal|tut|durdur|enselen|kovala|bagla)\w*\W*$|\bcal\w*\W+(?:diyorum|diyerek)\W*$"
)
_ASKS = re.compile(r"\b(?:mi|mu|ne olur)\W*$")  # the owner leaves the question mark out
_DISTRACTED = re.compile(r"\w+(?:ken|[iu]nc[ae])\b")  # 'bakarken', 'dönünce': the eye is elsewhere
_ARSON = re.compile(r"\b(?:ates\w*\s+ver\w*|ates\w*\s+yak\w*|tutustur\w*|alev\w*\s+ver\w*|\w+\s+yakiyorum|\w+\s+yakacagim)")
_THINGS = (
    ("elma", "Elma"), ("ekmek", "Ekmek"), ("kalkan", "Kalkan"), ("defter", "Defter"),
    ("paket", "Paket"), ("anahtar", "Anahtar"), ("bicak", "Bıçak"), ("hancer", "Hançer"),
    ("sise", "Şişe"), ("yuzuk", "Yüzük"), ("kolye", "Kolye"), ("kitap", "Kitap"), ("mektup", "Mektup"),
)
_CAUGHT = (
    "{n} bileğini yakalıyor. “Elini çek! Bir daha görürsem bu kadar nazik olmam.”",
    "{n} bir anda dönüp sana bakıyor. “Ne yaptığını sanıyorsun sen?”",
    "{n} elini tokatlıyor. “Hırsız mısın, deli mi? Defol!”",
    "{n} bileğini kıvırıp bırakıyor. “Bir daha uzatırsan o parmakları tek tek kırarım.”",
    "{n} yakana yapışıyor. “Gözüm üstünde, sıçan. Muhafız çağırmadan siktir git.”",
    "{n} elini havada yakalıyor, tırnakları etine geçiyor. “Yanlış kişiyi seçtin.”",
    "{n} soğuk soğuk gülüyor. “O kadar kolay mı sandın? Defol, yoksa pişman olursun.”",
    "{n} kolunu sertçe itiyor. “Bir dahakine o eli keser, kapıya çivilerim.”",
)
_NOTHING_THERE = (
    "Karıştırıp bakıyorsun; alınacak değerde bir şey çıkmıyor.",
    "Elini attığın yerden işe yarar bir şey çıkmıyor; elin boş dönüyor.",
    "Yokluyorsun ama para eden bir şey bulamıyorsun.",
    "Parmakların yalnız toz ve kırıntı buluyor; çalmaya değer bir şey yok.",
    "Aradığın yerde işe yarar hiçbir şey yok; boşuna risk aldın.",
    "Didikleyip bakıyorsun; birkaç değersiz kırıntıdan başka bir şey çıkmıyor.",
)
_NO_SUCH_THING = (  # D-229: a named thing that does not come to hand; never a money line
    "Elini attığın yerden bir {t} çıkaramıyorsun; elin boş dönüyor.",
    "Uzanıyorsun ama hiçbir {t} eline geçmiyor.",
    "Bir {t} için yokluyorsun ama elin boş dönüyor.",
    "Gözünle aradığın {t} orada yok; parmakların boşluğu kavrıyor.",
    "Elini uzatıyorsun ama ortada alınacak bir {t} yok.",
    "Aradığın {t} sandığın şey değilmiş; ortada öyle bir şey yok.",
)
_WONT_LIFT = (  # D-229: armour and shields never change hands this way (equipment_economy.is_armor_or_shield)
    "Uzanıyorsun ama {t} el çabukluğuyla alınacak bir şey değil: zırh ve kalkan bu yolla el değiştirmiyor.",
    "O {t} yerinden oynamıyor; zırh ve kalkan bu yolla el değiştirmiyor, elin boş dönüyor.",
    "Elin {t} kenarına değiyor ama zırh ve kalkan bu yolla el değiştirmiyor; geri çekiliyorsun.",
    "O {t} sırtta ve kayışlarla bağlı; zırh ve kalkan bu yolla el değiştirmiyor.",
    "Kayışlara uzanıyorsun ama {t} çekilip alınacak bir şey değil; zırh ve kalkan bu yolla el değiştirmiyor.",
    "Parmakların {t} tokasında takılıyor; zırh ve kalkan bu yolla el değiştirmiyor, eli boş çekiyorsun.",
)
_PURSE_EMPTY = (  # D-230: a lifted purse with no coin in it says so
    "Parmakların keseye ulaşıyor ama {n} kesesi boş dolaşıyor; tek bakır yok.",
    "Keseyi fark ettirmeden yokluyorsun; kesesi boş, {n} üzerinde tek bakır taşımıyor.",
    "Elin keseye giriyor ama kesesi boş: {n} bugün parasız.",
    "Kesenin ağzını açıyorsun ama {n} kesesi boş; içinde tek kuruş yok.",
    "Keseyi yokluyorsun; {n} kesesi boş, dibinde yalnız toz var.",
    "Parmakların kesenin dibine değiyor: {n} kesesi boş, bugün beş parasız.",
)
# D-251: which line of each table was said last; the next draw skips it (an old save has none).
_LINES_SAID = "bold_lines_said"


def fold(session, text: str) -> str:
    return session._normalize_turkish_typos(text)


def _bare(session, text: str) -> str:
    """The words outside any quotes, folded, one space apart and with no punctuation: what a sentence-end rule reads."""
    import living_world
    return " ".join(re.findall(r"\w+", fold(session, living_world._text_outside_quotes(text))))


def _tries_to_steal(session, text: Any) -> bool:
    import living_world
    if not isinstance(text, str):
        return False
    if getattr(session, "_front_kind", None) in {"speak_to", "say"}:
        return False  # the reading heard words to somebody: "... kesesini çalmak için zar atıyorum" said to a guard
    if ":" in text:
        return False  # "Muhafız: kesesini çalmaya çalışıyorum" is somebody else's line
    import game
    if game._has_explicit_attack_verb(living_world._text_outside_quotes(text)):
        return False  # a blow first: the attack route owns the line (HEAD behaviour)
    bare = _bare(session, text)
    tried = _STEAL_TRY.search(bare)
    if not tried or _NOT_A_TRY.search(bare) or _NOT_NOW.search(bare):
        return False
    return not _FIRST_DEED.search(bare[:tried.start()])  # "boğup kesesini çalmaya çalışıyorum": a deed came first


def is_theft(session, text: Any) -> bool:
    if not isinstance(text, str) or "?" in text:
        return False
    folded = fold(session, text)
    if bool(_STEAL.search(folded)) and not _NOT_STOLEN.search(folded):
        return True
    return _tries_to_steal(session, text)


def is_arson(session, text: Any) -> bool:
    return isinstance(text, str) and "?" not in text and bool(_ARSON.search(fold(session, text)))


def ensure_deeds(world: dict[str, Any]) -> list[Deed]:
    """The deed ledger itself (made empty on first use), so callers may append to it."""
    return world.setdefault("flags", {}).setdefault("deeds", [])


def _now(world: dict[str, Any]) -> int:
    return int((world.get("campaign_time") or {}).get("elapsed_seconds", 0) or 0)


def remember(session, kind: str, text: str, *, victim_id: str | None = None, seen: bool = True) -> Deed:
    """What was done, and who was standing there to see it.

    `witnesses` saw the player do it and `told` heard it from the player's own mouth: both
    can point at the player. `heard` only knows that it happened.
    """
    world = session.world_state
    witnesses = [npc["id"] for npc in session.active_npcs() if isinstance(npc.get("id"), str)] if seen else []
    ledger = ensure_deeds(world)
    deed: Deed = {
        "kind": kind, "text": text[:160], "location": world.get("location"), "victim_id": victim_id,
        "witnesses": witnesses, "turn": int(world.get("flags", {}).get("turn_index", 0) or 0),
        "at": _now(world), "heard": [], "told": [],
    }
    ledger.append(deed)
    del ledger[:-MAX_DEEDS]
    return deed


def _is_armed(npc: dict[str, Any]) -> bool:
    import game
    return bool(game._ARMED_ROLE.search(game._normalize_turkish_typos(str(npc.get("role", "")))))


def identifies(deed: Mapping[str, Any], npc_id: Any) -> bool:
    """This person can point at the player for it: they saw it or were told by the player."""
    return npc_id in deed.get("witnesses", []) or npc_id in deed.get("told", [])


def knows(deed: Mapping[str, Any], npc_id: Any) -> bool:
    return identifies(deed, npc_id) or npc_id in deed.get("heard", [])


NEARBY_SECONDS = 600  # people standing together have talked within minutes
TO_THE_POST_SECONDS = 3600  # someone who knows has walked to whoever keeps the peace


def _carry_news(world: dict[str, Any], now: int) -> None:
    """News moves only from a living person who has it: to whoever stands with them, then to the guards."""
    import local_places
    alive = [npc for npc in world.get("npcs", []) if isinstance(npc, dict)
             and npc.get("combat_status") != "dead" and isinstance(npc.get("id"), str)]
    for deed in world.get("flags", {}).get("deeds", []):
        if not isinstance(deed, dict) or not isinstance(deed.get("at"), int):
            continue
        carriers = [npc for npc in alive if knows(deed, npc["id"])]
        if not carriers:
            continue
        age = now - deed.get("found_at", deed["at"])
        towns = {local_places.settlement_of(world, npc.get("location")) for npc in carriers} - {None}
        for npc in alive:
            if knows(deed, npc["id"]):
                continue
            together = age >= NEARBY_SECONDS and any(c.get("location") == npc.get("location") for c in carriers)
            reported = (age >= TO_THE_POST_SECONDS and deed.get("kind") in {"killing", "arson"} and _is_armed(npc)
                        and local_places.settlement_of(world, npc.get("location")) in towns)
            if together or reported:
                deed.setdefault("heard", []).append(npc["id"])


def on_time(world: dict[str, Any], now: int) -> None:
    """The clock moved: fires go on and news moves. Only the clock calls this."""
    import world_reactions
    _tend_fires(world, now)
    world_reactions.discover(world, now)
    _carry_news(world, now)
    world_reactions.spread(world, now)


_FIRE_STAGES = (
    (0, "Tüten ateş", "Dumanı sokağa yayılan, yeni tutuşmuş bir ateş.", None),
    (600, "Yayılan yangın", "Alevler duvarları yalıyor; içerisi duman dolu.",
     "Pencerelerinden kalın bir duman taşıyor, içeride alevler yükseliyor."),
    (3600, "Yanmış kalıntılar", "Kararmış kirişler ve hâlâ sıcak kül.",
     "Kararmış kirişler, sıcak kül ve keskin bir yanık kokusu; burası artık kullanılmaz hâlde."),
)


def _way_out(world: dict[str, Any], location: Any) -> str | None:
    import exits
    return exits.way_out(world, location, open_if_needed=True)


def _door_out(world: dict[str, Any], location: Any) -> str | None:
    """The door of a place with walls (a fire's way to spread, a till's room); a street is open ground and has none."""
    import exits
    return None if living_world.scene_kind(world, location) == "city" else exits.way_out(world, location)


def _fires(world: dict[str, Any]) -> list[dict[str, Any]]:
    return [fire for fire in world.get("flags", {}).get("fires", []) if isinstance(fire, dict)]


def _fire_feature(world: dict[str, Any], fire: dict[str, Any]) -> dict[str, Any] | None:
    return next((feature for feature in world.get("features", [])
                 if isinstance(feature, dict) and feature.get("id") == fire.get("feature_id")), None)


def _tend_fires(world: dict[str, Any], now: int) -> None:
    for fire in _fires(world):
        stage = max(index for index, row in enumerate(_FIRE_STAGES) if now - fire["lit_at"] >= row[0])
        if stage <= fire["stage"]:
            continue
        fire["stage"] = stage
        feature = _fire_feature(world, fire)
        out = _door_out(world, fire["location"])
        if out is None:  # in the open a fire has nothing to take: it burns down and stops
            if feature is not None and stage == len(_FIRE_STAGES) - 1:
                feature.update(name="Sönmüş ateş", description="Kararmış bir leke ve soğuyan kül.")
            continue
        _, name, description, place_text = _FIRE_STAGES[stage]
        if feature is not None:
            feature.update(name=name, description=description)
        world["locations"][fire["location"]]["description"] = place_text
        for npc in world.get("npcs", []):
            if isinstance(npc, dict) and npc.get("location") == fire["location"] and npc.get("combat_status") != "dead":
                npc["location"] = out
                import monster_sense
                sense = world.get(monster_sense.KEY)
                if npc.get("id") == monster_sense.NPC_ID and isinstance(sense, dict):
                    sense["location_id"] = out  # the Yolcu's encounter goes out with it, or the save refuses the turn (D-137)


def _place_name(world: dict[str, Any], location: Any) -> str:
    place = world.get("locations", {}).get(location)
    return str(place.get("name") or "") if isinstance(place, dict) else ""


def fire_line(world: dict[str, Any]) -> str:
    """What a fire looks like from where the player stands; empty when none can be seen."""
    here = world.get("location")
    lines = []
    for fire in _fires(world):
        out = _door_out(world, fire["location"])
        if out is None or here not in (fire["location"], out):
            continue
        name = _place_name(world, fire["location"])
        if fire["stage"] == 0:
            lines.append(f"{name} tarafından ince bir duman yükseliyor.")
        elif fire["stage"] == 1:
            lines.append(f"{name} yanıyor; kalın duman göğe tırmanıyor, insanlar kapıdan uzaklaşıyor.")
        else:
            lines.append(f"{name} yanıp kül olmuş; geriye kararmış kirişler kalmış.")
    return " ".join(lines)


def is_burnt_or_burning(world: dict[str, Any], location: Any) -> bool:
    return any(fire["location"] == location and fire["stage"] >= 1 and _door_out(world, location) for fire in _fires(world))


def place_marks(world: dict[str, Any], location: Any) -> list[str]:
    """What has changed here that the player would see walking in; each shows once."""
    now = _now(world)
    people = {npc.get("id"): npc for npc in world.get("npcs", []) if isinstance(npc, dict)
              and npc.get("location") == location and npc.get("combat_status") != "dead"}
    marks = []
    for deed in world.get("flags", {}).get("deeds", []):
        if (isinstance(deed, dict) and deed.get("kind") == "theft_unseen" and not deed.get("shown")
                and deed.get("victim_id") in people and now - deed.get("at", now) >= NEARBY_SECONDS):
            deed["shown"] = True
            who = living_world.public_npc_name(people[deed["victim_id"]])
            item = str(deed.get("item") or "").casefold()
            marks.append(f"{who} ortalıkta {item} arıyor; yüzü asık." if item
                         else f"{who} durup kesesini yokluyor; yüzü asık, gözleri çevrede dolaşıyor.")
    if any(fire["location"] == location and fire["stage"] == 0 for fire in _fires(world)):
        marks.append("Yaktığın ateş köşede hâlâ için için tütüyor; duman tavana yayılıyor.")
    import world_reactions
    return marks + world_reactions.place_marks(world, location, people)


def _fire_note(world: dict[str, Any], npc: dict[str, Any]) -> str:
    import local_places
    notes = []
    for fire in _fires(world):
        out = _door_out(world, fire["location"])
        name = _place_name(world, fire["location"])
        if out is None or not name:
            continue
        if fire["stage"] < 2 and npc.get("location") in (fire["location"], out):
            notes.append(f" {name} tarafından duman yükseliyor, sen de görüyorsun.")
        elif fire["stage"] >= 2 and (local_places.settlement_of(world, npc.get("location"))
                                     == local_places.settlement_of(world, fire["location"])):
            notes.append(f" {name} yanıp kül oldu, bunu herkes biliyor.")
    return "".join(notes)


def _loss_note(world: dict[str, Any], npc: dict[str, Any], ledger: list[dict[str, Any]]) -> str:
    now = _now(world)
    missing = [deed for deed in ledger if deed.get("kind") == "theft_unseen" and deed.get("victim_id") == npc.get("id")
               and now - deed.get("at", now) >= NEARBY_SECONDS]
    if not missing:
        return ""
    item = str(missing[-1].get("item") or "").casefold()
    if item:
        return f" Bir süre önce {item} eksildiğini fark ettin; kimin aldığını bilmiyorsun. Görürsen tanırsın."
    return " Bir süre önce kesenin hafiflediğini fark ettin; kimin aldığını bilmiyorsun."


def speech_note(world: dict[str, Any], npc: dict[str, Any]) -> str:
    """What this person knows of what the player did, for their next line."""
    ledger = [deed for deed in world.get("flags", {}).get("deeds", []) if isinstance(deed, dict)]
    npc_id = npc.get("id")
    done_to_them = [deed for deed in ledger if deed.get("kind") == "assault" and deed.get("victim_id") == npc_id]
    seen = [deed["text"] for deed in ledger if npc_id in deed.get("witnesses", []) and deed not in done_to_them]
    told = [deed["text"] for deed in ledger if npc_id in deed.get("told", [])
            and npc_id not in deed.get("witnesses", [])]
    heard = [deed.get("rumour", deed["text"]) for deed in ledger
             if npc_id in deed.get("heard", []) and not identifies(deed, npc_id)]
    note = ""
    if done_to_them:
        struck = "sana vurup seni bayılttı" if any(deed.get("knocked_out") for deed in done_to_them) else "sana saldırdı"
        hurt = " Canın hâlâ yanıyor." if npc.get("current_hp", 1) < npc.get("max_hp", 0) else ""
        note = f" Karşındaki kişi {struck}; bunu sen yaşadın, unutmadın.{hurt} Bunu inkâr etme, ona göre davran."
    if seen:
        note += " Karşındaki kişinin şunları yaptığını kendi gözünle gördün: " + "; ".join(seen[-3:]) + \
            ". Ona buna göre davran; görmezden gelme."
    if told:
        note += " Karşındaki kişi sana kendi ağzıyla şunları söyledi: " + "; ".join(told[-3:]) + \
            ". Bunu unutmadın; duymamış gibi davranma."
    if heard:
        note += " Kentte şu konuşuluyor: " + heard[-1] + ". Kimin yaptığını bilmiyorsun."
        if _is_armed(npc):
            note += " Kan izi taşıyan ya da bunu söyleyen biri görürsen üstüne gidersin."
    import world_reactions
    return note + _loss_note(world, npc, ledger) + _fire_note(world, npc) + world_reactions.speech_note(world, npc)


_OWN_DEEDS = (
    (("killing",), re.compile(r"\b(?:oldurdum|geberttim|bogazladim|katil\w*\s+(?:benim|ben)\b|ben\w*\s+katil\w*)")),
    (("arson",), re.compile(r"\b(?:yaktim|kundakladim|tutusturdum|ates\w*\s+verdim)\b")),
    (("theft", "theft_unseen"), re.compile(r"\b(?:caldim|asirdim|yurttum|arakladim)\b")),
)


_ASKING = re.compile(r"\b(?:kimi|neyi|neden|niye|mi|mu|misin|musun)\b")  # "kimi öldürdüm biliyor musun" admits nothing


def _deed_meant(session, text: str, kinds: tuple[str, ...]) -> dict[str, Any] | None:
    """The real deed the words mean: the one naming its victim, else the latest, unless they name someone else."""
    world = session.world_state
    folded = fold(session, text)
    mine = [deed for deed in world.get("flags", {}).get("deeds", [])
            if isinstance(deed, dict) and deed.get("kind") in kinds]
    named = {npc.get("id") for npc in world.get("npcs", []) if isinstance(npc, dict)
             and session._entity_reference_in_text(npc.get("name", ""), folded)}
    if named:
        return next((deed for deed in reversed(mine) if deed.get("victim_id") in named), None)
    return mine[-1] if mine else None


def hear_confession(session, text: Any) -> bool:
    """The player said aloud that they did it: those here now have it from the player's own mouth.

    Only the knowing changes here. The line goes on to whoever answers it.
    """
    if not isinstance(text, str) or "?" in text:
        return False
    hearers = [npc["id"] for npc in session.active_npcs() if isinstance(npc.get("id"), str)]
    folded = fold(session, text)
    said = [kinds for kinds, pattern in _OWN_DEEDS if pattern.search(folded)]
    if not hearers or not said or _ASKING.search(folded):
        return False
    for kinds in said:
        deed = _deed_meant(session, text, kinds) or remember(session, "claim", f"“{text[:120]}”", seen=False)
        deed["told"] = sorted({*deed.get("told", []), *hearers})
    return True


def attacked(session, npc: dict[str, Any]) -> None:
    """Going for someone who meant no harm is a deed; a fight with an enemy is not."""
    if not npc.get("hostile"):
        import game
        world = session.world_state
        # "Marek'in", "bakır tokalı birinin": a name takes the apostrophe, a description read mid-sentence does not.
        whose = game._turkish_genitive_form(living_world.public_npc_name(npc))
        if not living_world.npc_name_known_to_player(npc):
            whose = living_world.turkish_initial_lower(whose.replace("'", ""))
        deed = remember(session, "assault", f"{living_world.turkish_initial_upper(whose)} üzerine yürüdü",
                        victim_id=npc.get("id"))
        deed["rumour"] = f"{whose} üzerine yürümüş"  # told by someone who only heard of it
        relationships.note(world, npc["id"], -3, f"attacked:{world.get('flags', {}).get('turn_index', 0)}")


def put_down(world: dict[str, Any], npc: dict[str, Any]) -> None:
    """The blow that knocked them out belongs to the assault they will remember."""
    for deed in reversed(ensure_deeds(world)):
        if deed.get("kind") == "assault" and deed.get("victim_id") == npc.get("id"):
            deed["knocked_out"] = True
            return


def killed(session, npc: dict[str, Any]) -> None:
    """Remember a death; who saw it answers when the turn is over."""
    world = session.world_state
    remember(session, "killing", f"{living_world.public_npc_name(npc)} öldürüldü", victim_id=npc.get("id"))
    flags = world.setdefault("flags", {})
    earlier = flags.get("fresh_killing")
    # Where it happened, and whether the victim was an enemy: hostile when they fell (defending oneself is no crime,
    # so no guard goes for the player over it; it is still remembered). A fight going on does not make the victim
    # an enemy. Knowingly accepted: a hostile who had already yielded or fallen and is finished off gets the same pass.
    fights_own = npc.get("hostile") is True
    if fights_own:
        for deed in reversed(ensure_deeds(world)):
            if deed.get("kind") == "killing" and deed.get("victim_id") == npc.get("id"):
                deed["in_fight"] = True
                break
    in_fight = fights_own and (not earlier or (isinstance(earlier, dict) and bool(earlier.get("in_fight"))))
    flags["fresh_killing"] = {"place": world.get("location"), "in_fight": in_fight}


def _open_air(world: dict[str, Any], place: Any) -> bool:
    """A street, a side street or open ground: nobody runs to a door there."""
    import local_places
    record = (world.get("locations") or {}).get(place)
    kind = record.get("place_kind") if isinstance(record, dict) else None
    return (living_world.scene_kind(world, place) in ("city", "wilderness")
            or bool(local_places.PLACE_KINDS.get(kind, {}).get("outdoors")))


def answer_to_killing(session, result: Any) -> None:
    """Those who saw it run, cry out or draw; the room does not go on pouring beer. A killing inside a fight waits
    (the flag stays) and is answered the turn the fight ends."""
    world = session.world_state
    flags = world.setdefault("flags", {})
    if not flags.get("fresh_killing") or world.get("combat", {}).get("active"):
        return
    pending = flags.pop("fresh_killing")
    here = world.get("location")
    if isinstance(pending, dict) and pending.get("place") != here:
        return  # the fight ended somewhere else (a flight): those who saw it are not here
    if not isinstance(result, dict) or session.character.get("current_hp", 0) <= 0:
        return
    import game
    import talk_mode
    present = session.active_npcs()
    armed = [npc for npc in present if game._ARMED_ROLE.search(fold(session, str(npc.get("role", ""))))]
    unarmed = [npc for npc in present if npc not in armed]
    way_out = _way_out(world, here) if unarmed else None  # the side street is written only for someone who runs
    turn = int(flags.get("turn_index", 0) or 0)
    lines = []
    if armed and not (isinstance(pending, dict) and pending.get("in_fight")):
        guard = armed[0]
        guard["hostile"] = True
        session.start_combat(guard)
        lines.append(f"{living_world.public_npc_name(guard)} silahını çekip üstüne yürüyor: “Dur orada, katil!”")
    for npc in unarmed:
        name = living_world.public_npc_name(npc)
        if way_out is None:
            npc["frightened_by_player"] = turn
            lines.append(f"{name} geri çekilip bağırıyor; gözünü senden ayırmıyor.")
            continue
        npc["location"] = way_out
        if flags.get("active_npc_id") == npc.get("id"):
            talk_mode.close(world, "witness_fled")
        lines.append(f"{name} bağırarak {'kalabalığın içine' if _open_air(world, here) else 'kapıya'} koşuyor.")
    if lines:
        result["narration"] = " ".join([str(result.get("narration") or ""), *lines]).strip()


LOST_SIGHT_TURNS = 4


def answer_to_known_doer(session, result: Any) -> None:
    """A guard who saw it, or heard it from the player's own mouth, goes for them on sight."""
    world = session.world_state
    if (not isinstance(result, dict) or world.get("combat", {}).get("active")
            or session.character.get("current_hp", 0) <= 0):
        return
    turn = int(world.get("flags", {}).get("turn_index", 0) or 0)
    outcome = result.get("action_result") if isinstance(result.get("action_result"), dict) else {}
    if outcome.get("action") == "flee":  # the player got away: whoever was here has lost them for a while
        for npc in session.active_npcs():
            npc["lost_sight_turn"] = turn
        return
    grave = [deed for deed in world.get("flags", {}).get("deeds", [])
             if isinstance(deed, dict) and deed.get("kind") in {"killing", "arson"} and not deed.get("in_fight")]
    guard = next((npc for npc in session.active_npcs()
                  if _is_armed(npc) and turn - npc.get("lost_sight_turn", -LOST_SIGHT_TURNS) >= LOST_SIGHT_TURNS
                  and any(identifies(deed, npc.get("id")) for deed in grave)), None)
    if guard is None:
        return
    guard["hostile"] = True
    session.start_combat(guard)
    named = "katil" if any(deed["kind"] == "killing" and identifies(deed, guard.get("id")) for deed in grave) else "kundakçı"
    line = f"{living_world.public_npc_name(guard)} silahını çekip üstüne yürüyor: “Dur orada, {named}!”"
    result["narration"] = " ".join([str(result.get("narration") or ""), line]).strip()


def fresh_line(session, kind: str, table: tuple[str, ...]) -> str:
    """A line from the table, never the one this table gave last time (D-251)."""
    flags = session.world_state.setdefault("flags", {})
    said = flags.get(_LINES_SAID)
    if not isinstance(said, dict):
        said = flags[_LINES_SAID] = {}
    index = session.rng.choice([i for i in range(len(table)) if i != said.get(kind)])
    said[kind] = index
    return table[index]


def _pick_line(session, npc: dict[str, Any]) -> str:
    name = living_world.public_npc_name(npc)
    return fresh_line(session, "caught", _CAUGHT).format(n=name)


def _check(session, skill: str, dc: int) -> dict[str, Any]:
    character = session.character
    return session.perform_skill_check(
        skill, dc, character["modifiers"], character.get("proficient_skills") or [],
        character.get("proficiency_bonus") or 2,
        expertise_skills=character.get("expertise_skills") or (),
    )


_COUNTER = re.compile(r"\btezgah\w*")
_PURSE_WORD = re.compile(r"\b(?:kese\w*|cuzdan\w*|para(?:si\w*|sini|yi)?)\b")
_SOFTENED = {"k": "[kg]", "p": "[pb]", "t": "[td]"}  # "yüzük" -> "yüzüğünü", "kitap" -> "kitabını", "paket" -> "paketi"


def _thing_named(folded: str) -> str | None:
    return next((label for stem, label in _THINGS
                 if re.search(re.escape(stem[:-1]) + _SOFTENED.get(stem[-1], re.escape(stem[-1])), folded)), None)


def _gear_pattern(key: str) -> str:
    return r"\b" + re.escape(key[:-1]) + _SOFTENED.get(key[-1], re.escape(key[-1]))


def _named_gear(folded: str) -> str | None:
    """D-229: the catalog weapon a line names ("askıdaki mızrağı" -> Mızrak), the longest name first."""
    import weapon_catalog
    return next((weapon_catalog.TURKISH_LABELS[key] for key in sorted(weapon_catalog.TURKISH_LABELS, key=len, reverse=True)
                 if re.search(_gear_pattern(key), folded)), None)


# D-229 third review: a clause that names the thing and says it is not there ("hiç mızrak yok", "askı boş") shows nothing
_SAID_NONE = re.compile(r"\b(?:yok(?:tu|tur|mus)?|degil(?:di|dir|mis)?|bos(?:tu|mus)?)\b|\bkalma(?:di|mis)\w*"
                        # (bound words: "yokuş", "bostan", "boşluk" hide nothing)
                        # fourth review: "hiçbir", a verb said in the negative ("bulunmuyor", "görmüyorsun"), "göremiyor",
                        # "gitmiş", "satılmış", "bomboş"
                        r"|\b(?:hicbir\w*|\w+m[iu]yor\w*|bulunm\w*|gorem\w*|git(?:ti|mis)\w*|satil(?:di|mis)\w*|bombos\w*"
                        # D-278: "çalınmış", "alınmış", "götürmüşler", "kaybolmuş", "eksik", "yeller"; lone "hiç" says nothing is gone
                        r"|calin(?:di|mis)\w*|alin(?:di|mis)\w*|goturmus\w*|goturdu\w*|kaybol\w*|eksik\w*|yeller)")


def _longer_names_out(folded: str, thing: str) -> str:
    """D-229 fourth review: the clause with every longer catalog name blanked, so "büyük kılıç" shows no "kılıç"."""
    import weapon_catalog
    own = weapon_catalog.fold(thing)
    for key in sorted(weapon_catalog.TURKISH_LABELS, key=len, reverse=True):
        if len(key) > len(own) and own in key:
            folded = re.sub(_gear_pattern(key), " ", folded)
    return folded


def _shown(session, thing: str) -> str | None:
    """D-229: the latest of the scene's narrations (the last three the player read) that showed the thing, or None.

    The newest narration that names the thing decides: it shows the thing only if a clause names it without saying
    it is gone or not there."""
    import weapon_catalog
    pattern = _gear_pattern(weapon_catalog.fold(thing))
    told = list(getattr(session, "recent_dm_narrations", None) or [])[-3:]
    for text in reversed(told):
        clauses = [clause for clause in re.split(r"[.;:!?,\n]", weapon_catalog.fold(text))
                   if re.search(pattern, _longer_names_out(clause, thing))] if isinstance(text, str) else []
        if clauses:  # "mızraksız": the weapon's own word says none
            return text if any(not _SAID_NONE.search(clause) and not re.search(pattern + r"\w*s[iu]z\b", clause)
                               for clause in clauses) else None
    return None


# D-229 review: the showings (place, weapon) already turned into a real item; a place gives one narration-made item,
# ever, whatever the weapon and whoever is robbed of it (third review: the narration's words are not in the mark, since
# the model describes the same rack again each turn; fourth review: the place alone caps it)
SHOWN_GEAR_MADE = "shown_gear_made"


def _showing(world: dict[str, Any], weapon_id: str) -> str:
    return f"{world.get('location')}|{weapon_id}"


def _place_used_its_showing(world: dict[str, Any]) -> bool:
    """D-229 fourth review: one narration-made item per place, ever, whatever the weapon; a word list the next review
    finds a gap in cannot make more than one thing anywhere."""
    place = str(world.get("location"))
    return any(key.rpartition("|")[0] == place for key in _showings_made(world))


def _showings_made(world: dict[str, Any]) -> list[str]:
    """The written marks, read safely: anything but a list of strings counts as none."""
    made = world.get(SHOWN_GEAR_MADE)
    return [key for key in made if isinstance(key, str)] if isinstance(made, list) else []


def _holds_no_shown_gear(world: dict[str, Any], person: dict[str, Any]) -> bool:
    """A shopkeeper's things are the shop's stock and a stat-block creature carries none (D-231)."""
    return (person.get("role") == "Shopkeeper" or bool(person.get("shop_id")) or "statblock" in person
            or "monster_stat_block" in person
            or any(isinstance(shop, dict) and shop.get("shopkeeper_id") == person.get("id")
                   for shop in world.get("shops") or []))


def _carried(session, person: dict[str, Any] | None, thing: str) -> Any:
    """The thing as the person carries it (D-108): an entry of their own inventory named like it, or None. A catalog
    weapon is the same weapon under any of its names (D-229)."""
    from weapon_catalog import lookup
    if person is None:
        return None
    weapon = lookup(thing)
    for entry in person.get("inventory") or []:
        name = entry.get("name") if isinstance(entry, dict) else entry
        if isinstance(name, str) and (_thing_named(fold(session, name)) == thing or (
                weapon is not None and (lookup(name) or {}).get("weapon_id") == weapon["weapon_id"])):
            return entry
    return None


def _empty_line(session, thing: str | None = None) -> str:
    """What an empty hand says: a named thing is told as that thing (armour as armour), never as money (D-229)."""
    if thing is None:
        return fresh_line(session, "empty", _NOTHING_THERE)
    import equipment_economy
    if equipment_economy.is_armor_or_shield({"name": thing}):
        return fresh_line(session, "wont_lift", _WONT_LIFT).format(t=thing.lower())
    return fresh_line(session, "no_such_thing", _NO_SUCH_THING).format(t=thing.lower())


def _hand_to_whom(session, text: str) -> dict[str, Any] | None:
    import combat_lifecycle
    people = combat_lifecycle.pointed_targets(session, text)
    if len(people) == 1:
        return people[0]
    world = session.world_state
    flags = world.get("flags", {})
    present = session.active_npcs()
    active = next((npc for npc in present if npc.get("id") == flags.get("active_npc_id")), None)
    if active is not None:
        return active
    return present[0] if len(present) == 1 else None


def _reply(session, narration: str, action: str, status: str, check: dict[str, Any] | None,
           changes: list[str], *, advance: bool = True, **extra: Any) -> dict[str, Any]:
    if advance:  # False: the offer card this one follows already closed the turn
        turn_close.advance(session.world_state)
    result = {"action": action, "status": status, "state_changes": changes, "direct_response": narration, **extra}
    if check is not None:
        import game
        result = {**check, **result}  # the whole roll, so the player sees the dice like any other check
        result.update(outcome=game._skill_result_category(check["result"]),
                      success=check["result"] == "BAŞARILI", skill=check.get("skill"), dc=check.get("dc"),
                      roll=check.get("roll"), total=check.get("total"), check_result=check["result"])
    else:
        result["success"] = True
    return {"messages": session.messages, "narration": narration, "model_calls": 0, "action_result": result}


def _steal_dc(session, folded: str, watcher: dict[str, Any] | None) -> int:
    """No one there or a turned back is the easy roll, a face looking at you the middling one; a guard is one step more."""
    import game
    easy, medium, hard = (game.DIFFICULTY_DC[name] for name in ("easy", "medium", "hard"))
    if watcher is None:
        return easy
    armed = game._ARMED_ROLE.search(fold(session, str(watcher.get("role", ""))))
    if _DISTRACTED.search(folded):
        return medium if armed else easy
    return hard if armed else medium


TILL_REFILLS_SECONDS = 24 * 3600


def _coin_to_take(world: dict[str, Any], person: dict[str, Any] | None) -> bool:
    """Coin is someone's: a person at hand, or the till of a place with a door, once a day. Open ground holds none."""
    if person is not None:
        return True
    import local_places
    here, now = world.get("location"), _now(world)
    indoors = _door_out(world, here) is not None and local_places.settlement_of(world, here) != here
    return indoors and not any(
        deed.get("till") and deed.get("location") == here and now - deed.get("at", now) < TILL_REFILLS_SECONDS
        for deed in ensure_deeds(world))


def _purse_of(world: dict[str, Any], person: dict[str, Any]) -> int:
    """What a person carries: their written wallet (D-207: written when they are made, or on an old save's first
    load). One nobody wrote yet holds what would have been written for them (D-170)."""
    wallets = world.setdefault("currency", {})
    if person["id"] in wallets:
        return max(0, int(wallets[person["id"]]))
    import equipment_economy
    return equipment_economy.person_purse(world, person)


def _steal(session, text: str) -> dict[str, Any]:
    folded = fold(session, text)
    victim = _hand_to_whom(session, text)
    present = session.active_npcs()
    watcher = victim or (present[0] if present else None)  # with several in the room, somebody sees the hand
    check = _check(session, "Sleight of Hand", _steal_dc(session, folded, watcher))
    world = session.world_state
    # a purse named in the line is a coin theft, whatever else it names ("bıçağıyla oynayan adamın kesesini")
    thing = None if _PURSE_WORD.search(folded) else (_thing_named(folded) or _named_gear(folded))
    if check["result"] != "BAŞARILI":
        if watcher is None:
            return _reply(session, _empty_line(session, thing), "theft", "failed", check, [])
        relationships.note(world, watcher["id"], -3, f"caught_stealing:{world.get('flags', {}).get('turn_index', 0)}")
        remember(session, "theft", "seni soymaya kalktı", victim_id=watcher["id"])["rumour"] = (
            f"{living_world.public_npc_name(watcher)} soyulmak istenmiş")
        return _reply(session, _pick_line(session, watcher), "theft", "caught", check,
                      ["relationships"], npc_id=watcher["id"])
    # D-170: only the victim's own purse or a real till holds coin; somebody merely watching is no till
    if thing is None and not _coin_to_take(world, victim):
        return _reply(session, _empty_line(session), "theft", "empty", check, [])
    if thing is None:
        coins = session.rng.randint(5, 40)
        wallets = world.setdefault("currency", {})
        if victim is not None:  # D-170: the coin comes out of their purse; none is made
            purse = _purse_of(world, victim)
            coins = min(coins, purse)
            if coins <= 0:  # D-230: same draw as before, so the seeded rolls after it stay the same
                line = fresh_line(session, "purse_empty", _PURSE_EMPTY).format(n=living_world.public_npc_name(victim))
                return _reply(session, line, "theft", "empty", check, [])
            wallets[victim["id"]] = purse - coins
        wallets["player"] = wallets.get("player", 0) + coins
        if victim is not None:
            remember(session, "theft_unseen", f"{living_world.public_npc_name(victim)} soyuldu",
                     victim_id=victim["id"], seen=False)
        else:
            remember(session, "theft_unseen", f"{_place_name(world, world.get('location'))} içinden para eksildi",
                     seen=False)["till"] = True
        narration = f"Parmakların sessizce işini görüyor: kesende {coins} bakır daha var. Kimse fark etmedi."
        return _reply(session, narration, "theft", "stolen", check, ["currency"], coins_cp=coins)
    # D-108: the thing leaves the victim's own inventory; a good on a counter is the place's stock (sold here
    # without a count, R-12); anything else nobody here carries is not there to take
    import equipment_economy
    from weapon_catalog import lookup
    made = None  # the index of a shown weapon written into the victim's inventory this turn
    showing = None  # the showing this theft uses up
    weapon = lookup(thing)
    told = _shown(session, thing) if victim is not None and weapon is not None else None
    if told and not _holds_no_shown_gear(world, victim):
        # D-229 (K5 b): a catalog weapon the narration showed is a real thing of the person in the scene; one showing
        # gives one item, since the same narration stays shown for turns and names no one person
        equipment_economy.give_person_gear(world, victim)  # what they carry anyway is written first, never lost
        if not _place_used_its_showing(world):
            showing = _showing(world, weapon["weapon_id"])
            if _carried(session, victim, thing) is None:
                made = len(victim.setdefault("inventory", []))
                victim["inventory"].append(thing)  # given its identity by materialize below
    if _carried(session, victim, thing) is not None:
        try:
            equipment_economy.materialize(world)
            item = _carried(session, victim, thing)
            equipment_economy.move(world, item, victim["inventory"], world.setdefault("inventory", []), victim["id"])
        except equipment_economy.EquipmentError:  # worn armour, an unreachable or unresolved hand: not to be lifted
            if made is not None:  # the refused try made nothing
                del victim["inventory"][made]
            return _reply(session, _empty_line(session, thing), "theft", "empty", check, [])
        if showing is not None:  # taken, made or carried: this showing gives nothing more
            world[SHOWN_GEAR_MADE] = [*_showings_made(world), showing]
        if isinstance(item, dict) and isinstance(victim.get("item_consents"), dict):
            victim["item_consents"].pop(item.get("item_id"), None)  # a stolen thing carries no leave to give it
        remember(session, "theft_unseen", f"{living_world.public_npc_name(victim)} elinden {thing.lower()} eksildi",
                 victim_id=victim["id"], seen=False)["item"] = thing
    elif _COUNTER.search(folded) and any(key == fold(session, thing) for key, _label, _cp in _PRICES):
        world.setdefault("inventory", []).append(thing)
        remember(session, "theft_unseen", f"{_place_name(world, world.get('location'))} tezgâhından {thing.lower()} eksildi", seen=False)["item"] = thing
    else:
        return _reply(session, _empty_line(session, thing), "theft", "empty", check, [])
    narration = f"Elin hızlı: {thing.lower()} artık sende, kimse bakmıyor."
    return _reply(session, narration, "theft", "stolen", check, ["player.inventory"], item=thing)


def _burn(session) -> dict[str, Any]:
    check = _check(session, "Survival", 10)
    present = session.active_npcs()
    if check["result"] != "BAŞARILI":
        return _reply(session, "Kıvılcım bir türlü tutmuyor; elinde yalnız is kokusu kalıyor.",
                      "arson", "failed", check, [])
    world = session.world_state
    here = world.get("location")
    # The flame, its clock and the deed are one fact: a place still ablaze keeps its one fire,
    # a burnt-out one takes a new fire with its own clock, and no room for a flame means no fire at all.
    if not any(fire["location"] == here and fire["stage"] < len(_FIRE_STAGES) - 1 for fire in _fires(world)):
        feature = session.create_local_feature({
            "name": _FIRE_STAGES[0][1], "description": _FIRE_STAGES[0][2], "location": here,
        })
        if not isinstance(feature, dict):
            return _reply(session, "Kıvılcım tutacak gibi oluyor ama alev bir yere tutunamadan sönüyor.",
                          "arson", "failed", check, [])
        fire: Fire = {"location": here, "lit_at": _now(world), "stage": 0, "feature_id": feature.get("id")}
        world.setdefault("flags", {}).setdefault("fires", []).append(fire)
    remember(session, "arson", f"{_place_name(world, here)} içinde ateş yaktı")
    narration = "Kıvılcım tutuyor; duman yükselmeye, ardından alev yalamaya başlıyor."
    if present:
        narration += f" {living_world.public_npc_name(present[0])} sana dönüp bağırıyor: “Deli misin sen?”"
    return _reply(session, narration, "arson", "lit", check, ["features"])


_POCKETS = re.compile(r"\b(?:ustunu|uzerini|cebini|ceplerini|kesesini)\b.*\b(?:ar\w*|al\w*|bak\w*|yokl\w*)|\bsoyuyorum\b")
_CORPSE = re.compile(r"\b(?:ceset\w*|cesed\w*|olunun|oluyu|oluye)\b")
_CORPSE_VERB = re.compile(r"\b(?:ar[ai]\w*|al\w*|bak\w*|yokl\w*|incele\w*|soy\w*|karistir\w*)")
_PRICES = shop_trade.PRICES  # one list, said and charged
_BUY = re.compile(r"\b(?:alayim|alirim|aliyorum|ver|versene|getir|getirsene|istiyorum|isterim)\b")
_SERVER = shop_trade.SERVER  # one rule for who serves


def _search_body(session, text: str) -> dict[str, Any] | None:
    import equipment_economy
    import fallen
    folded = fold(session, text)
    corpse = bool(_CORPSE.search(folded) and _CORPSE_VERB.search(folded))
    if not corpse and not _POCKETS.search(folded):
        return None
    world = session.world_state
    bodies = fallen.here(world)
    named = fallen.named_in(session, text, bodies)
    if named is None:
        far = fallen.named_elsewhere(session, text)
        if far is not None:
            return _reply(session, fallen.lies_elsewhere(world, far), "loot", "body_elsewhere", None, [])
    if not bodies or (not corpse and named is None
                      and any(session.named_by_sight(npc, folded) for npc in session.active_npcs())):
        return None
    body = named or next((npc for npc in bodies if not npc.get("searched")), bodies[0])
    who = living_world.public_npc_name(body)
    if body.get("searched"):
        return _reply(session, f"{who} üzerinde alınacak başka bir şey kalmamış.", "loot", "already_searched", None, [])
    taken = _strip_body(world, body)  # D-231: what they carried comes too, through the one owner of items
    body["searched"] = True
    wallets = session.world_state.setdefault("currency", {})
    coins = _purse_of(session.world_state, body)  # D-206: what the dead carried, and no more; the purse is emptied
    wallets[body["id"]] = 0
    wallets["player"] = wallets.get("player", 0) + coins
    found = ([f"{coins} bakır"] if coins else []) + [equipment_economy.label(item) for item in taken]
    narration = (f"{who} üzerinde {' ve '.join(found)} buluyorsun; artık senin." if found
                 else f"{who} üzerinde işe yarar bir şey çıkmıyor.")
    changes = ["currency"] + (["player.inventory"] if taken else [])
    return _reply(session, narration, "loot", "searched", None, changes, coins_cp=coins)


def _strip_body(world: dict[str, Any], body: dict[str, Any]) -> list[Any]:
    """Every item a body carries moves to the player's bag, as a loot does (corpse source); armour and anything the
    owner refuses stays on the body."""
    import equipment_economy
    if not body.get("inventory"):
        return []
    equipment_economy.materialize(world)
    taken = []
    for item in list(body["inventory"]):
        try:
            equipment_economy.move(world, item, body["inventory"], world.setdefault("inventory", []),
                                   f"corpse:{body['id']}")
        except equipment_economy.EquipmentError:
            continue
        if isinstance(body.get("item_consents"), dict):
            body["item_consents"].pop(item.get("item_id"), None)  # a looted thing carries no leave to give it
        taken.append(item)
    return taken


def coin_label_gp(name: object) -> int | None:
    """The gold a whole coin label names ("10 Altın", "15 GP"), or None for anything else ("10 Parşömen")."""
    match = re.fullmatch(r"(\d+) (?:Altın|GP)", str(name))
    return int(match.group(1)) if match else None


def settle_coin_labels(world: dict[str, Any]) -> None:
    """"8 Altın" written in the pack becomes real money: at new-character creation, and in an older save the first time money is spent."""
    kept = []
    wallets = world.setdefault("currency", {})
    for item in world.get("inventory", []):
        name = item.get("name") if isinstance(item, dict) else item
        gp = coin_label_gp(name)
        if gp is not None:
            wallets["player"] = wallets.get("player", 0) + gp * 100
        else:
            kept.append(item)
    world["inventory"] = kept


_ROOM = re.compile(r"\boda(?:y[ai])?\b")
_WALKS = re.compile(r"\b(?!gece)(?:gid|git|gir|gec|yuru|yaklas)\w*")
_ROOM_ASK = re.compile(r"\b(?:tut\w*|kirala\w*|ver\w*|alayim|alirim|aliyorum|istiyorum|isterim)\b")
_PRICE_ASKED = re.compile(r"\b(?:ne kadar|kac\w*|fiyat\w*|var mi|var midir)\b")
_ROOM_PRICE = 50  # a modest inn stay, 5 silver a night


def room_price(world: dict[str, Any], npc: dict[str, Any] | None) -> int:
    """What a night's room costs with whoever serves here; the house price until a haggled cut is written."""
    import economic_actions
    return _ROOM_PRICE - shop_trade._cut(npc or {}, "room", economic_actions.game_day(world))


def room_note(npc: dict[str, Any], text: Any, *, world: dict | None = None) -> str:
    """Only when rooms are what is being talked of: otherwise whoever serves would sell a bed in every reply."""
    if not _SERVER.search(living_world.normalize_text(npc.get("role"))) or not _ROOM.search(living_world.normalize_text(text)):
        return ""
    price = room_price(world or {}, npc)
    shown = f"{price // 10} gümüş" if price % 10 == 0 else f"{price} bakır"
    return f"Burada kalacak oda verilir, gecelik {shown}; oda yok deme."


def _priced_in(folded: str) -> tuple[str, str, int] | None:
    """The thing on the list the words name, as a word of its own: 'biraz' and 'birader' are no beer."""
    return shop_trade.priced_in(folded)


def price_note(npc: dict[str, Any], text: Any, *, world=None) -> str:
    """What whoever serves says a thing costs is what the purse will pay for it: one list, said and charged."""
    folded = living_world.normalize_text(text)
    if not _SERVER.search(living_world.normalize_text(npc.get("role"))) or not (
            _priced_in(folded) or _PRICE_ASKED.search(folded)):
        return ""
    prices = ", ".join(f"{line['label']} {line['unit_cp']} bakır" for line in shop_trade.goods(world, npc))
    return f"Burada fiyatlar şöyle: {prices}. Fiyat sorulursa bunları söyle, başka fiyat söyleme."
_ROOM_DAY = 24 * 3600


def _server_here(session) -> dict[str, Any] | None:
    return next((npc for npc in session.active_npcs() if _SERVER.search(fold(session, str(npc.get("role", ""))))), None)


def _wants_the_bed(folded: str) -> bool:
    import timed_gameplay
    return bool(_ROOM_ASK.search(folded) or timed_gameplay._SLEEPING.search(folded))


COIN_NOT_TENDERED = "Uzattığın para hesaba katılmadı; kesende kalıyor."


def held_out_coin(session, purpose: Literal["room", "goods"]) -> int | None:
    """Coin held out with this line for a room or the counter, taken off the hand so it can never turn into a gift card.

    Under this turn's money decision the coin is the decision's: only the operation it names gets it, once
    (`money_owner.claim`), and coin meant for something else stays in hand for its own owner. With no decision (no
    front reading) the coin in hand is read as before.
    """
    import money_owner
    if money_owner.current(session) is not None:
        coin = money_owner.claim(session, purpose)
        if coin is not None:
            session._coin_paid = None
            session._handed_note = None
        return coin
    paid = getattr(session, "_coin_paid", None)
    session._coin_paid = None
    session._handed_note = None
    if not paid:
        return None
    amount = paid[0]
    return amount if type(amount) is int and amount > 0 else None


def _tender_or_none(world: dict[str, Any], amount: int | None, price: int, purse: int) -> int | None:
    """C1: the coin held out pays the price when price <= coin <= purse; otherwise it is ignored with a note."""
    return amount if amount is not None and price <= amount <= purse else None


def take_room(session, text: str, *, server=None, requested: bool = False,
              walk_to_bed: bool = False) -> dict[str, Any] | None:
    """A night's room asked for: whoever serves here opens the room card; nothing is paid by the words.

    The price is the house's own (_ROOM_PRICE) and, when the card is confirmed, it goes to nobody: the inn keeps no
    purse, the sink total is kept in the ledger (D5). A room the player already holds here is just shown; a refusal
    or a short purse opens no card. Coin held out with the line is the card's tender when it covers the price and
    the purse holds it, and is ignored with a note otherwise.

    Returns {"line", "paid": 0, "room", "status", "reason_code", "offer_id", "coin_seen"}; "room" is True only for a
    room already held (status "held").

    Under this turn's money decision the words are not read (design §12 D29), whoever calls this (the walk to bed
    in game._sleep_after_walk too): a `room` decision opens the card with the person it names, as `decided` does,
    and any other decision (gift, tip, a past payment, a bribe, unclear, goods) opens none.
    """
    import money_owner
    decision = money_owner.current(session)
    if decision is not None:
        server = _decision_server(session, decision) if decision.kind == "room" else None
        return None if server is None else _open_room(session, server)
    if not requested and not walk_to_bed and getattr(session, "_front_economic_none", False):
        return None  # `walk_to_bed`: the walk to a bed is no free-line room word; its card still opens (and sleep waits)
    folded = fold(session, text)
    if server is None:
        server = _server_here(session)
    else:
        server = next((npc for npc in session.active_npcs() if npc.get("id") == server.get("id")), None)
    if (server is None or not _SERVER.search(fold(session, str(server.get("role", ""))))
            or (not requested and not (_ROOM.search(folded) and _wants_the_bed(folded)))):
        return None
    return _open_room(session, server)


def _open_room(session, server: dict[str, Any]) -> dict[str, Any]:
    """The room card with whoever serves, as `take_room` describes it, whatever words asked for it."""
    import economic_actions
    import world_reactions
    world = session.world_state
    who = living_world.public_npc_name(server)
    coin = held_out_coin(session, "room")
    note = f" {COIN_NOT_TENDERED}" if coin is not None else ""
    answer = {"paid": 0, "room": False, "reason_code": None, "offer_id": None, "coin_seen": coin is not None}
    if world_reactions.refuses(world, server):
        return {**answer, "line": world_reactions.refusal_line(server) + note, "status": "refused",
                "reason_code": "npc_refuses"}
    now = world.get("campaign_time", {}).get("elapsed_seconds", 0)
    held = (world.get("flags") or {}).get("inn_room")
    if isinstance(held, dict) and held.get("place") == world.get("location") and now < held.get("until", 0):
        return {**answer, "line": f"{who} başıyla merdivenleri gösteriyor. “Odan yukarıda, duruyor.”{note}",
                "room": True, "status": "held"}
    price = room_price(world, server)
    tender = _tender_or_none(world, coin, price, economic_actions.wallet_total_cp(world))
    if tender is not None:
        note = ""
    prepared = economic_actions.prepare_from_turn(
        session, economic_actions.turn_proposal("room", str(server.get("id")), tender_cp=tender))
    if prepared.status == "prepared" and prepared.offer is not None:
        session._set_scene_active_npc(server, world.get("flags", {}).get("turn_index", 0))
        paid_with = f" Uzattığın {tender} bakır bu kartın parası sayılıyor." if tender is not None else ""
        return {**answer, "status": "offered", "offer_id": prepared.offer.offer_id,
                "line": (f"{who} başıyla merdivenleri gösteriyor. “Gecelik {price} bakır.” "
                         f"{prepared.public_message.replace(f': en çok {price} bakır.', '.')}{paid_with}{note}")}  # D-334: price said once
    if prepared.reason_code == "purse_below_base":
        return {**answer, "status": "clarification", "reason_code": prepared.reason_code,
                "line": f"{who} kesene bakıp başını sallıyor. “Parası yoksa oda da yok.”{note}"}
    if prepared.status == "refused":
        return {**answer, "status": "refused", "reason_code": prepared.reason_code,
                "line": world_reactions.refusal_line(server) + note}
    return {**answer, "status": "clarification", "reason_code": prepared.reason_code,
            "line": prepared.public_message + note}


_ROOM_RECEIPT = {"held": "rented", "offered": "offered", "refused": "refused"}


def _room_reply(session, room: dict[str, Any]) -> dict[str, Any]:
    """The receipt of a room line: a card asked for, a room held, a no. No coin moved, so none is in the changes."""
    status = _ROOM_RECEIPT.get(room["status"]) or ("no_money" if room.get("reason_code") == "purse_below_base"
                                                    else "clarification")
    reply = _reply(session, room["line"], "lodging", status, None, [], price_cp=0, offer_id=room.get("offer_id"))
    if room.get("coin_seen"):
        reply["action_result"]["coin_seen_by"] = "room"
    return reply


def _room_asked(session, text: str) -> dict[str, Any] | None:
    """'Oda ne kadar?' is answered with what a room really costs, by whoever serves; a bed asked for in the same line opens the room card."""
    if getattr(session, "_front_economic_none", False):
        return None
    folded = fold(session, text)
    server = _server_here(session)
    if server is None or not _ROOM.search(folded) or _WALKS.search(folded):  # 'odaya giriyorum' is a walk
        return None
    if _wants_the_bed(folded):
        return _room_reply(session, take_room(session, text))
    if "?" not in text and not _PRICE_ASKED.search(folded):
        return None
    return room_quote(session, server)


def room_quote(session, server):
    """The same bound server quotes the engine price; no proposal, tender or room right is written."""
    import world_reactions
    if world_reactions.refuses(session.world_state, server):
        return _reply(session, world_reactions.refusal_line(server), "lodging", "refused", None, [])
    who = living_world.public_npc_name(server)
    price = room_price(session.world_state, server)
    shown = f"{price // 10} gümüş" if price % 10 == 0 else f"{price} bakır"
    return _reply(session, f"{who} başıyla merdivenleri gösteriyor. “Gecelik {shown}; yukarıda boş oda var.”",
                  "lodging", "quoted", None, [], npc_id=server.get("id"))


def _buy(session, text: str) -> dict[str, Any] | None:
    folded = fold(session, text)
    if not _WALKS.search(folded):
        room = take_room(session, text)
        if room is not None:
            return _room_reply(session, room)
    return shop_offer(session, text)


def _coin_seen(reply: dict[str, Any], coin: int | None) -> dict[str, Any]:
    if coin is not None:
        reply["action_result"]["coin_seen_by"] = "purchase"
    return reply


def _with_tender(session, server: dict[str, Any], key: str, coin: int | None) -> dict[str, Any]:
    """Open the counter's offer; coin held out is its tender when price <= coin <= purse, and is ignored otherwise.

    When this turn's money decision bought these goods from this person and kept the change, the offer also carries
    the decision's tip (`tip_cp`, Python's own figure: the coin held out over the price; design §3b, §11 D1), and the
    line tells the price, the tip and the one total a confirmation pays. The tip is written only when the coin held
    out is exactly that total.
    """
    world = session.world_state
    quoted = shop_trade.quote(world, server["id"], key, 1)
    tender = _tender_or_none(world, coin, quoted["total_cp"], quoted["purse_cp"]) if quoted is not None else None
    tip = _decided_tip(session, server, key, tender, quoted)
    reply = _open_offer(session, server, key)
    if tender is not None:
        world["flags"]["counter_offer_v1"]["tender_cp"] = tender
    elif coin is not None:
        _say_too(reply, COIN_NOT_TENDERED)
    if tip:
        world["flags"]["counter_offer_v1"]["tip_cp"] = tip
        reply["narration"] = reply["narration"].split(" “")[0]  # D-334: this line says the price; not twice
        _say_too(reply, f"{tr_case.upper_first(quoted['label'])} {quoted['unit_cp']} bakır + bahşiş {tip} bakır = "
                        f"{tender} bakır; onaylarsan {tender} bakır geçer.")
    import economic_actions
    economic_actions.cancel_prepared(
        world, actor_id="player", predicate=lambda offer: offer.counter_binding is not None
        and not shop_trade.binding_matches(world, offer))
    return _coin_seen(reply, coin)


def _say_too(reply: dict[str, Any], text: str) -> None:
    reply["narration"] = f"{reply['narration']} {text}"
    reply["action_result"]["direct_response"] = reply["narration"]


def _decided_tip(session, server: dict[str, Any], key: str, tender: int | None, quoted: dict[str, Any] | None) -> int:
    """The tip this turn's money decision kept for these goods with this person, when the coin held out is the price
    and that tip; 0 otherwise. The model never gives the figure: the money owner worked it out from the coin."""
    import money_owner
    decision = money_owner.current(session)
    if (decision is None or decision.kind != "goods" or decision.npc_id != str(server.get("id"))
            or decision.goods_key != key or quoted is None or tender is None):
        return 0
    tip = decision.tip_cp
    return tip if type(tip) is int and tip > 0 and tender == quoted["total_cp"] + tip else 0


_COUNTER_TIPS = ("tip_cp", "tip_after_cp")  # the panel-"yes" tip on the offer, and the panel-"no" waiting tip (D34)


def close_declined_counter(world: dict[str, Any], npc_id: str, part: str) -> None:
    """Only this counter's declined goods close; a declined tip leaves the goods."""
    if part == "tip":
        drop_counter_tip(world, npc_id)
        return
    opened = (world.get("flags") or {}).get("counter_offer_v1")
    if (isinstance(opened, dict) and opened.get("npc_id") == npc_id
            and (part == "*" or part == "goods:" + str(opened.get("key")))):
        world["flags"].pop("counter_offer_v1")

def drop_counter_tip(world: dict[str, Any], npc_id: str) -> bool:
    """Take the tip off this person's counter offer (a tip they declined, design §3b item 1); True if one was there.

    Both the offer's own tip and a tip waiting for after the goods go. The goods' offer stays, and the coin it takes
    is the price: a tender above the price is brought down to it, so no part of the dropped tip is paid or counted.
    """
    opened = (world.get("flags") or {}).get("counter_offer_v1")
    if not isinstance(opened, dict) or opened.get("npc_id") != npc_id:
        return False
    dropped = [field for field in _COUNTER_TIPS if field in opened]
    for field in dropped:
        opened.pop(field)
    if not dropped or "tender_cp" not in opened:
        return bool(dropped)
    quoted = shop_trade.quote(world, str(npc_id), str(opened.get("key")), 1)
    tender = opened["tender_cp"]
    if quoted is None or type(tender) is not int:
        opened.pop("tender_cp")
    elif tender > quoted["total_cp"]:
        opened["tender_cp"] = quoted["total_cp"]
    return True


def repair_counter_tip(world: dict[str, Any]) -> list[str]:
    """Drop a counter offer's tip that is not a whole number of copper of at least 1; the offer itself stays.

    Run on load (design §11 D7): a broken tip never fails the save, it is only left out, and each one is logged.
    """
    import economic_actions
    opened = (world.get("flags") or {}).get("counter_offer_v1") if isinstance(world, dict) else None
    if not isinstance(opened, dict):
        return []
    dropped = []
    for field in _COUNTER_TIPS:
        value = opened.get(field)
        if field in opened and not (type(value) is int and 1 <= value <= economic_actions.MAX_CP):
            opened.pop(field)
            dropped.append(f"counter_offer_v1.{field}")
    for name in dropped:
        logger.warning("repair_counter_tip dropped %s", name)
    return dropped


def _decided_or_spoken(session, server: dict[str, Any] | None, requested: bool) -> dict[str, Any] | None:
    """The decision's own offer, or None for a room asked for in talk that the person answers first (D-425)."""
    import money_owner
    return None if not requested and money_owner.room_by_speech(session, server) else decided(session)


def shop_offer(session, text: str, server: dict[str, Any] | None = None, *, requested: bool = False) -> dict[str, Any] | None:
    """A line that wants something on the list opens the counter's offer. Words move no coin and no goods:
    only the one counter trade (shop_trade.commit) does, at the price this offer shows.

    Under this turn's money decision the words are not read: the decision alone says which offer opens (`decided`),
    also for a line said straight to whoever serves, except a room asked for in talk with no coin held out: that one
    is answered by the person's speech first and its card opens after the reply (`money_owner.room_by_speech`)."""
    import money_owner
    if money_owner.current(session) is not None:
        return _decided_or_spoken(session, server, requested)
    folded = fold(session, text)
    wanted = shop_trade.priced_in(folded)
    server = server if server is not None else _server_here(session)
    walking = _WALKS.search(folded)  # the order follows the walk
    if wanted is None or server is None or walking or (not requested and ("?" in text or not _BUY.search(folded))):
        return None
    return _counter_offer(session, server, wanted[0])


def _counter_offer(session, server: dict[str, Any], key: str) -> dict[str, Any]:
    """The counter's offer for these goods with whoever serves, or their refusal; coin held out is read as tender."""
    world = session.world_state
    # Coin put down with the order is no payment: it stays in the purse, and nobody is told it changed hands.
    # It is read before it is cleared, as the offer's tender when it covers the price (C1).
    coin = held_out_coin(session, "goods")
    import world_reactions
    if world_reactions.refuses(world, server):
        return _coin_seen(_reply(session, world_reactions.refusal_line(server), "shop_offer", "refused", None, [],
                                 npc_id=server.get("id")), coin)
    if shop_trade.quote(world, server["id"], key, 1) is None:
        # Words of another counter's list: this counter says what it does sell, and nothing opens.
        import refusals
        label = next(label for row_key, label, _ in shop_trade.PRICES if row_key == key)
        facts = {"item": label, "have": on_the_counter(world, server)}
        line = refusals.text_for("not_sold_here", **facts)
        refusals.note(session, "not_sold_here", npc_id=server.get("id"), **facts)
        reply = _reply(session, line, "shop_offer", "clarification", None, [], npc_id=server.get("id"),
                       reason_code="not_sold_here")
        reply["action_result"]["success"] = False
        return _coin_seen(reply, coin)
    return _with_tender(session, server, key, coin)


def on_the_counter(world: dict[str, Any], server: Any) -> str:
    """What this counter's list holds, as said: 'bira, şarap, tabak yemek'."""
    return ", ".join(line["label"] for line in shop_trade.goods(world, server))


def decided(session) -> dict[str, Any] | None:
    """The offer this turn's money decision names, opened whatever the words say (design §12 D29).

    A `room` decision opens the room card with the person it names and a `goods` decision the counter's offer for
    those goods, whether the model or the engine's structure made it; the coin held out is their tender only through
    `money_owner.claim`, and with no coin they open with none. Any other decision (gift, tip, a past payment, a bribe,
    unclear) opens neither: None, and no word is read for it. None too when there is no decision.
    """
    import money_owner
    decision = money_owner.current(session)
    if decision is None or decision.kind not in ("room", "goods"):
        return None
    server = _decision_server(session, decision)
    if server is None:
        return None
    if decision.kind == "room":
        return _room_reply(session, _open_room(session, server))
    return _counter_offer(session, server, decision.goods_key)


def _decision_server(session, decision) -> dict[str, Any] | None:
    """The person a money decision names, when they are here."""
    return next((npc for npc in session.active_npcs() if npc.get("id") == decision.npc_id), None)


def offer_still_open(world: dict[str, Any], npc: Any) -> dict[str, Any] | None:
    """The offer this person opened a line or two ago, while no counter trade has settled since."""
    opened = (world.get("flags") or {}).get("counter_offer_v1")
    if not isinstance(opened, dict) or not isinstance(npc, dict) or opened.get("npc_id") != npc.get("id"):
        return None
    turn, number = opened.get("turn"), opened.get("seq")
    if type(turn) is not int or number != shop_trade.seq(world):
        return None
    return opened if 0 <= world.get("flags", {}).get("turn_index", 0) - turn <= 2 else None


def standing_offer(session, server: Any, buys: int | None = None) -> dict[str, Any] | None:
    """Coin held out for an open offer pays nothing: the offer stands, read fresh, and only the counter trade takes it."""
    import world_reactions
    opened = offer_still_open(session.world_state, server)
    if (opened is None or not shop_trade.is_vendor(session.world_state, server)
            or world_reactions.refuses(session.world_state, server)):
        return None
    reply = _with_tender(session, server, opened["key"], held_out_coin(session, "goods"))
    if buys is None or (shop_trade.quote(session.world_state, server["id"], opened["key"], 1) or {}).get("total_cp") != buys:
        return reply
    done = shop_trade.prepare_keep_change(session, server["id"], opened["key"], buys)  # D-334: the exact price buys
    card = _reply(session, done.public_message, "narrative", done.status, None, [], advance=False, reason_code=done.reason_code)
    return {**card, "action_result": {**card["action_result"], "success": done.status == "prepared"}}


def _open_offer(session, server: dict[str, Any], key: str) -> dict[str, Any]:
    world = session.world_state
    offer = shop_trade.quote(world, server["id"], key, 1)
    session._set_scene_active_npc(server, world.get("flags", {}).get("turn_index", 0))
    world["flags"]["served_turn"] = world["flags"].get("turn_index", 0)  # 'duydun mu birşey' next is for them
    world["flags"]["counter_offer_v1"] = {"npc_id": server["id"], "key": key, "seq": offer["seq"],
                                          "turn": world["flags"]["served_turn"],
                                          "unit_cp": offer["unit_cp"]}
    label = offer["label"]
    who = living_world.public_npc_name(server)
    line = f"{who} tezgâha dayanıyor. “{tr_case.upper_first(label)} {offer['unit_cp']} bakır. Kaç tane?”"
    import npc_statements
    npc_statements.record(world, server, "", line, turn=None)
    return _reply(session, line, "shop_offer", "offer_open", None, [], offer=offer, npc_id=server["id"])


def _can_be_done(session, text: Any) -> bool:
    """The reading names the deed; a line that only asks about it does nothing, whatever the reading says."""
    return isinstance(text, str) and "?" not in text and not _ASKS.search(fold(session, text))


def _steals(session, text: Any, deed: str | None) -> bool:
    """The reading's word on theft stands; only an open "çalmak için"-style try is engine-owned when it found none."""
    if deed is None:
        return is_theft(session, text)
    if not _can_be_done(session, text):
        return False
    if _NOT_STOLEN.search(fold(session, text)):
        return False
    if deed == "steal":  # the reading's own deed, never on speech, a past, refused, later, wished or pretended line
        bare = _bare(session, text)
        return _stolen_now(session, text, bare) and not (_LOOKS.search(bare) and not _TAKES.search(bare))
    # D-094 R-7: a reading's check never moves coin (Sleight of Hand is also hiding, palming, putting, giving back);
    # with no deed only the engine's own open-try words can.
    return deed == "" and _tries_to_steal(session, text)


def _stolen_now(session, text: str, bare: str) -> bool:
    """The reading's steal on a line done now: not speech, a past, refused, later, wished or pretended line."""
    return (":" not in text and getattr(session, "_front_kind", None) not in {"speak_to", "say"}
            and not _NOT_THIS_TURN_END.search(bare) and not _PAST_OR_LATER.search(bare)
            and not _DEED_NOT_NOW.search(bare) and not _ONLY_A_WISH.search(bare) and not _NOT_DONE.search(bare))


def _looks_before_stealing(session, text: Any, deed: str | None) -> bool:
    """D-224 review: the reading says steal, but the line looks and names no plain taking. It is asked, never done
    unasked; a yes plays the theft."""
    if deed != "steal" or not _can_be_done(session, text) or _NOT_STOLEN.search(fold(session, text)):
        return False
    bare = _bare(session, text)
    return _stolen_now(session, text, bare) and bool(_LOOKS.search(bare)) and not _TAKES.search(bare)


def _said_yes_to_the_look(session, text: Any) -> bool:
    """D-224 third review: "evet" to the asked look plays this very line again, and its new reading may be no theft;
    the yes still takes (the same shape ``game._heavy_allowed`` reads)."""
    confirmed = getattr(session, "_heavy_confirmed", None)
    allowed = confirmed.get("allowed") if isinstance(confirmed, dict) else None
    return (isinstance(allowed, list) and confirmed.get("said") == str(text)
            and ["deed", None, "steal_look"] in allowed)


# "Muhafızın üstünü inceliyorum": a present, first-person, finished sentence; "... söylüyorum", "... dedim", a wish or a
# question about it is speech or no act.
_INSPECT_PERSON = re.compile(
    r"^(?:\w+\s+){1,4}(?:ustunu|uzerini|kiyafetlerini|kiyafetini|donanimini|zirhini|silahini)\s+"
    r"(?:(?:dikkatle|yakindan|bir\s+kez\s+daha)\s+)?(?:inceliyorum|suzuyorum|kontrol\s+ediyorum)$"
)
_NOT_A_PERSON = re.compile(r"\b(?:masa|cese[td]|tezgah|sandik|kapi|duvar|raf|zemin|yer|harita|tabela|levha|kitap|defter)\w*")


def looks_person_over(session, text: Any) -> bool:
    """"Muhafızın üstünü inceliyorum": the player looks someone over; the narrator describes, they are not spoken to."""
    if not isinstance(text, str) or "?" in text:
        return False
    bare = _bare(session, text)
    return bool(_INSPECT_PERSON.search(bare)) and not _NOT_A_PERSON.search(bare)


def is_act_not_talk(session, text: Any) -> bool:
    """A line that tries something the dice settle (a scare) or looks a person over is an act on them, not speech.

    The words outside quotes decide, so the dice or the description come from the engine and the narrator, not from
    the person's stock answer (D-098, D-099).
    """
    import game
    if not isinstance(text, str) or "?" in text:
        return False
    if (getattr(session, "_front_check", "") in game._READING_CHECKS
            and getattr(session, "_front_kind", None) in {"attempt", "unclear", "grab"}):
        return True  # D-094: the reading named a try (social or world) it did not hear as speech; the dice answer, not a stock line
    return game.open_scare_try(text) or looks_person_over(session, text)


_FILLER = frozenset({"ben", "su", "bu", "bi", "de", "da", "ki", "lutfen", "o", "simdi", "tamam", "evet"})
_ONE_OF_THEM = re.compile(r"\b(?:bir|1)\s+(?:tane|adet)\b")


def _bought_the_open_offer(session, text: str) -> dict[str, Any] | None:
    """"Bir tane alıyorum" after the counter asked "Kaç tane?": the same typed counter trade the panel's buy sends.

    Only with this person's offer still open, one of the goods the offer names, a buying verb, no other goods and no
    coin in the line; the trade itself (price, stock, purse, receipt) is `shop_trade.commit` through the typed
    `/item shop_buy` owner, so the Undo and save checks of that path stay."""
    import equipment_economy
    server = _server_here(session)
    world = session.world_state
    folded = fold(session, text)
    opened = offer_still_open(world, server) if server is not None else None
    if (opened is None or "?" in text or not _ONE_OF_THEM.search(folded) or not _BUY.search(folded)
            or _WALKS.search(folded) or getattr(session, "_coin_paid", None) or getattr(session, "_front_coin", 0)
            or re.search(r"\d", _ONE_OF_THEM.sub("", folded))):
        return None
    quoted = shop_trade.quote(world, server["id"], opened["key"], 1)
    if quoted is None or not quoted["can_pay"] or opened.get("unit_cp") != quoted["unit_cp"]:
        return None  # the price the offer showed is the price paid
    who = set(fold(session, f"{living_world.public_npc_name(server)} {server.get('role', '')}").split())
    left = [word for word in _BUY.sub(" ", _ONE_OF_THEM.sub(" ", folded)).split()
            if word not in who and word not in _FILLER and not word.startswith(opened["key"])]
    if left:
        return None  # the line names something else (a sword, a room): it is not this offer's count
    return equipment_economy.execute(
        session, f"/item shop_buy {shlex.quote(str(server['id']))} {opened['key']} 1 {quoted['seq']} {quoted['total_cp']}")


def resolve(session, text: Any, deed: str | None = None, *, ask=None) -> dict[str, Any] | None:
    """deed is what the front reading found, the empty text for nothing; None means no reading, so the words decide.

    D-109: ``ask(act)`` is called right before a theft or a fire would be done; a reply it gives is the turn instead.

    A money decision this turn owns the room and the counter (design §12 D29): its room or goods offer opens whatever
    the words say, and any other decision skips both. The room and purchase words are read only with no decision.
    """
    import money_owner
    if isinstance(text, str) and text.lstrip().startswith("/"):
        return None  # a typed command has its own owner; the word lists never read it
    if isinstance(text, str):
        if money_owner.current(session) is None:
            bought = _bought_the_open_offer(session, text)
            if bought is not None:
                return bought
        if money_owner.current(session) is not None:
            settled = decided(session) or (_search_body(session, text) if "?" not in text else None)
        else:
            settled = _room_asked(session, text) or ((_search_body(session, text) or _buy(session, text))
                                                     if "?" not in text else None)
        if settled is not None:
            return settled
    if _steals(session, text, deed):
        return (ask("steal") if ask else None) or _steal(session, text)
    if ask is not None and (_looks_before_stealing(session, text, deed) or _said_yes_to_the_look(session, text)):
        return ask("steal_look") or _steal(session, text)  # D-224 review: a look is asked; only a yes takes
    if is_arson(session, text) if deed is None else deed == "burn" and _can_be_done(session, text):
        return (ask("burn") if ask else None) or _burn(session)
    return None
