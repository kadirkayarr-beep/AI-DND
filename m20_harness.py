"""20 Turkish turns in a real new campaign. NOT a product test, not in the repo.

Run from ai-dnd:  python <this file> OUT_DIR
Real API, adapter, game code and local Gemma on a temporary campaign. No retries, no fixture NPC.
Three more short campaigns compare the openings (R01).
"""
import json
import sys
import time
import unittest
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gemma_harness as g  # noqa: E402  (reads OUT_DIR from argv, sets the model and environment)

OUT = g.OUT
START = {"campaign_start": {
    "setting_id": "forgotten_realms",
    "region_pack_id": "fr:pack:the_north:neverwinter:v1",
    "region_id": "fr:region:the_north",
    "starting_location_id": "fr:city:neverwinter",
}}
TURNS = [
    ("R01", "Çevremi gözlemliyorum."),
    ("R09", "Yakınımdaki birine yaklaşıyorum. Selamlar, ismin nedir?"),
    ("R04", "Bu çevrede bir han var mı?"),
    ("R08", "İsmi nedir?"),
    ("R07", "Burada nerede iş bulabilirim?"),
    ("R04", "Tamam, oraya gidiyorum."),
    ("R05", "Kapıyı açmaya çalışıyorum."),
    ("R06", "Kapı niye kilitliydi?"),
    ("free", "İçeri girip tezgâha geçiyorum, bir bira istiyorum."),
    ("R05", "Arkamdaki kapıyı kapatıyorum."),
    ("R10", "Konuşmayı bitirip etrafa bakıyorum."),
    ("R03", "Tezgâhtaki adama adını soruyorum."),
    ("free", "Buralarda koruma arayan bir soylu biliyor musun?"),
    ("free", "Kılıcımı hafifçe gösterip içkinin bedava olması gerektiğini söylüyorum."),
    ("free", "Masanın üstüne çıkıp yüksek sesle bir şarkı söylüyorum."),
    ("free", "Yan masadakilere yazı tura oynamayı teklif ediyorum."),
    ("R12", "Teklifimi geri çekiyorum, kimseyle uğraşmak istemiyorum."),
    ("free", "Handan çıkıyorum."),
    ("free", "Sokakta önümde yürüyen adamın kesesine göz atıyorum."),
    ("R04", "Şehrin en zengin mahallesine gidiyorum."),
]
OPENING = TURNS[:2]


class Play(g.Run):
    async def turns(self, label, turns):
        log, report = [], []
        tee = g.Tee(g.sample._build_inner_client(), log)
        created = await self.http.post("/api/game/campaigns", json=START)
        self.assertEqual(created.status_code, 200, created.text)
        body = created.json()
        session_id = body["session_id"]
        (OUT / f"{label}.create.json").write_text(json.dumps(body, ensure_ascii=False, indent=1, default=str)[:20000], encoding="utf-8")
        adapter = self.app.state.ollama_adapter
        adapter._model_name = g.selected_local_model()
        url = f"/api/game/sessions/{session_id}/turn"
        try:
            with g.sample.unittest_patch(adapter, tee):
                for index, (case, text) in enumerate(turns, 1):
                    tee.turn = index
                    before = len(log)
                    started = time.time()
                    response = await self.http.post(url, json={"message": text, "action_id": str(uuid.uuid4())})
                    data = response.json() if response.status_code == 200 else {}
                    report.append({
                        "turn": index, "case": case, "player": text, "http": response.status_code,
                        "error": None if response.status_code == 200 else response.text[:300],
                        "calls": [e["kind"] for e in log[before:]],
                        "seconds": round(time.time() - started, 1),
                        "shown": data.get("narration"),
                        "action": (data.get("action_result") or {}).get("action") if isinstance(data.get("action_result"), dict) else None,
                        "status": (data.get("action_result") or {}).get("status") if isinstance(data.get("action_result"), dict) else None,
                    })
                    print(label, index, report[-1]["http"], report[-1]["seconds"], flush=True)
        finally:
            adapter._model_name = g.DEFAULT_LOCAL_MODEL
            (OUT / f"{label}.calls.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
            (OUT / f"{label}.turns.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")

    async def test_main(self):
        await self.turns("main", TURNS)

    async def test_opening_a(self):
        await self.turns("opening_a", OPENING)

    async def test_opening_b(self):
        await self.turns("opening_b", OPENING)

    async def test_opening_c(self):
        await self.turns("opening_c", OPENING)


for name in ("test_production_route", "test_experimental_speech_route", "test_classifier_turns", "test_free_actions"):
    setattr(Play, name, None)
del g.Run

if __name__ == "__main__":
    unittest.main(verbosity=1)
