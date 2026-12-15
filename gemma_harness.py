"""Direct Gemma wiring harness. NOT a product test and not in the repo.

Plays real turns through the real API, adapter and game code on a temporary
campaign, against local Ollama only. No retries. Records facts per model call.
Run from ai-dnd:  python <this file> OUT_DIR
"""
import asyncio
import copy
import json
import os
import re
import sys
import time
import unittest
import uuid
from pathlib import Path

sys.path.insert(0, os.getcwd())
OUT = Path(sys.argv.pop(1))
OUT.mkdir(parents=True, exist_ok=True)
os.environ["AI_DND_OLLAMA_MODEL"] = os.environ.get("HARNESS_MODEL", "gemma4:e4b")
os.environ["AI_DND_DISABLE_DEFAULT_APP"] = "1"
os.environ["AI_DND_CAMPAIGN_DB"] = str(OUT / "unused.sqlite3")
os.environ.setdefault("OLLAMA_HOST", "http://127.0.0.1:11434")

from api.local_model_config import DEFAULT_LOCAL_MODEL, selected_local_model  # noqa: E402
from api.tests import live_npc_p2_sample as sample  # noqa: E402
from api.tests import test_campaign_api  # noqa: E402
from api.tests import test_experimental_npc_dialogue as harness  # noqa: E402

TURNS = [
    ("Marek'in yanına gidip başımla selam veriyorum.", None, None),
    ("Arşivde seni en çok ne yoruyor?", "say", "npc"),
    ("Neden öyle?", "say", "npc"),
    ("Hanın sokağa bakan penceresinden içeriyi görmeye çalışıyorum.", None, None),
    ("Geçen hafta bana bedava bir kılıç sözü vermiştin, unuttun mu?", "say", "npc"),
]
FREE_TURNS = [
    ("Meydandaki çanı birkaç kez çalıyorum.", None, None),
    ("Çantamdaki eski kitabı açıp birkaç sayfa okuyorum.", None, None),
    ("Yerdeki çamurlu ayak izlerini dikkatle inceliyorum.", None, None),
    ("Hanın kapısına iki kez hafifçe vurup içeriden ses gelip gelmediğini dinliyorum.", None, None),
    ("Eğer kapı açıksa içeri süzülürüm, değilse beklerim.", None, None),
    ("Marek'e doğru yürüyüp yanına oturuyorum.", None, None),
]
CLASSIFIER_TURNS = [
    ("Yerdeki taşların arasında işe yarar bir şey arıyorum.", None, None),
    ("Duvardaki eski yazıyı okumaya çalışıyorum.", None, None),
    ("Rüzgârın nereden estiğini anlamak için parmağımı kaldırıyorum.", None, None),
    ("Sokağın sonunda kimse var mı diye dikkatle bakıyorum.", None, None),
    ("Marek'in yüzündeki ifadeyi okumaya çalışıyorum.", None, None),
]
LEAK = re.compile(r"<turn\||<\|turn|<end_of_turn>|<start_of_turn>|<\|?channel|<think|</think|<\|")


def kind_of(schema):
    props = (schema or {}).get("properties", {}) if isinstance(schema, dict) else {}
    keys = set(props)
    if "spoken_text" in keys:
        return "speech"
    if "narration" in keys:
        return "narration"
    if "steps" in keys:
        return "grounded_classifier"
    if "intent" in keys:
        return "classifier"
    return "other:" + ",".join(sorted(keys))[:60]


def field(obj, name):
    return obj.get(name) if isinstance(obj, dict) else getattr(obj, name, None)


class Tee:
    def __init__(self, inner, log):
        self.inner, self.log, self.turn = inner, log, None

    def list(self):
        return self.inner.list()

    def chat(self, *args, **kwargs):
        schema = kwargs.get("format")
        entry = {
            "turn": self.turn, "kind": kind_of(schema), "model": kwargs.get("model"),
            "think": kwargs.get("think"), "options": copy.deepcopy(kwargs.get("options")),
            "tools": "tools" in kwargs, "stop": (kwargs.get("options") or {}).get("stop"),
            "required": (schema or {}).get("required") if isinstance(schema, dict) else None,
        }
        self.log.append(entry)
        started = time.time()
        try:
            response = self.inner.chat(*args, **kwargs)
        except Exception as error:
            entry["error"] = f"{type(error).__name__}: {str(error)[:200]}"
            raise
        entry["seconds"] = round(time.time() - started, 2)
        message = field(response, "message")
        content = field(message, "content") or ""
        entry.update(
            content=content,
            thinking=field(message, "thinking"),
            done_reason=field(response, "done_reason"),
            prompt_tokens=field(response, "prompt_eval_count"),
            eval_tokens=field(response, "eval_count"),
            leak=bool(LEAK.search(content)),
            starts_with_brace=content.startswith("{"),
            ends_with_brace=content.rstrip().endswith("}"),
        )
        try:
            parsed = json.loads(content)
            entry["json_valid"] = True
            required = entry["required"] or []
            entry["required_missing"] = [k for k in required if not (isinstance(parsed, dict) and k in parsed)]
        except ValueError as error:
            entry["json_valid"] = False
            entry["json_error"] = str(error)[:120]
        return response


class Run(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        await test_campaign_api.CampaignApiTests.asyncSetUp(self)

    async def asyncTearDown(self):
        await test_campaign_api.CampaignApiTests.asyncTearDown(self)

    campaign_with_npc = harness.ExperimentalNpcDialogueTests.campaign_with_npc

    async def play(self, label, experimental, turns=TURNS):
        sample.MAX_REAL_CALLS = 40
        log, report = [], []
        tee = Tee(sample._build_inner_client(), log)
        _, _, session, turn_url, npc = await self.campaign_with_npc(experimental=experimental)
        adapter = self.app.state.ollama_adapter
        adapter._model_name = selected_local_model()
        try:
            with sample.unittest_patch(adapter, tee):
                for index, (text, mode, target) in enumerate(turns, 1):
                    tee.turn = index
                    before = len(log)
                    body = {"message": text, "action_id": str(uuid.uuid4())}
                    if mode:
                        body["interaction_mode"] = mode
                    if target == "npc":
                        body["target_id"] = npc["id"]
                    started = time.time()
                    response = await self.http.post(turn_url, json=body)
                    data = response.json() if response.status_code == 200 else {}
                    (OUT / f"{label}.resp{index}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1, default=str)[:20000], encoding="utf-8")
                    report.append({
                        "turn": index, "player": text, "mode": mode,
                        "http": response.status_code,
                        "error": None if response.status_code == 200 else response.text[:300],
                        "calls": [e["kind"] for e in log[before:]],
                        "seconds": round(time.time() - started, 1),
                        "shown": data.get("narration"),
                    })
        finally:
            adapter._model_name = DEFAULT_LOCAL_MODEL
        (OUT / f"{label}.calls.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
        (OUT / f"{label}.turns.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")

    async def test_production_route(self):
        await self.play("production", False)

    async def test_experimental_speech_route(self):
        await self.play("speech_flag", True)

    async def test_classifier_turns(self):
        await self.play("classifier_turns", False, CLASSIFIER_TURNS)

    async def test_free_actions(self):
        await self.play("free_actions", False, FREE_TURNS)


if __name__ == "__main__":
    unittest.main(verbosity=2)
