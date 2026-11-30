"""Scripted model clients shared by the turn tests that must not import another test module for them (D-477).

``LocalPersonModel`` answers the local-person route with one proposal; ``RumourSpeechClient`` answers the one speech
call with a fixed packet and keeps the schema and prompt it was sent.
"""
from __future__ import annotations

import copy
import json

from api.tests.speech_double import routed_chat, speech_packet

SPOKEN = "Kuzeyde Eski Mahzen diye bir yer varmış, öyle duydum."
MENTION = {"kind": "place", "name": "Eski Mahzen", "place_kind": "archive", "about": "Kuyunun altında"}


class RumourSpeechClient:
    """Model boundary: answers the one speech call with a fixed packet and keeps the schema it was sent."""

    def __init__(self, mentions, spoken=SPOKEN):
        self.formats = []
        self.prompts = []

        def answer(kwargs):
            self.formats.append(copy.deepcopy(kwargs["format"]))
            self.prompts.append(json.dumps(kwargs.get("messages"), ensure_ascii=False))
            return speech_packet(spoken, "", mentions)

        self._chat = routed_chat({"speech": answer})

    def list(self):
        return {"models": [{"model": "qwen3:8b"}]}

    def chat(self, *args, **kwargs):
        return self._chat(*args, **kwargs)


class LocalPersonModel:
    def __init__(self):
        self.force_proposal = True

    def list(self):
        return {"models": [{"model": "qwen3:8b"}]}

    def chat(self, *args, **kwargs):
        properties = kwargs.get("format", {}).get("properties", {})
        schema = kwargs.get("format", {})
        npc_ids = schema.get("properties", {}).get("target", {}).get(
            "properties", {}
        ).get("npc_id", {}).get("enum", [])
        npc_id = next((item for item in npc_ids if item), None)
        if "spoken_text" in properties:
            # Default NPC route: one structured speech packet for the addressed person.
            return {"message": {"content": json.dumps({
                "spoken_text": "Hoş geldin, selamını aldım.", "stage_direction": "",
            }, ensure_ascii=False)}}
        if "narration" in properties:
            packet = {
                "intent": "dialogue",
                "action": "dialogue",
                "target": {
                    "type": "npc",
                    "reference": "kıyı balıkçısı",
                    "npc_id": npc_id,
                    "evidence_quote": "Yosun lekeli pelerinli balıkçıya",
                },
                "completion": "unclear",
                "confidence": 1.0,
                "narration": "Balıkçı selamını sıcak bir baş hareketiyle karşılıyor.",
                "interaction": {
                    "operation": "none",
                    "quote": "Yosun lekeli pelerinli balıkçıya selam veriyorum.",
                    "conversation": None,
                },
            }
            return {"message": {"content": json.dumps(packet, ensure_ascii=False)}}
        if npc_id is not None and not self.force_proposal:
            return {"message": {"content": json.dumps({
                "intent": "dialogue",
                "action": "dialogue",
                "target": {
                    "type": "npc",
                    "reference": "kıyı balıkçısı",
                    "npc_id": npc_id,
                    "evidence_quote": "Yosun lekeli pelerinli balıkçıya",
                },
                "completion": "unclear",
                "confidence": 1.0,
            }, ensure_ascii=False)}}
        if "local_person_proposal" not in properties:
            return {"message": {"content": json.dumps({
                "intent": "dialogue",
                "action": "dialogue",
                "target": {"type": "none", "reference": ""},
                "completion": "unclear",
                "confidence": 1.0,
            }, ensure_ascii=False)}}
        return {
            "message": {
                "content": json.dumps({
                    "intent": "dialogue",
                    "action": "dialogue",
                    "target": {"type": "none", "reference": ""},
                    "completion": "unclear",
                    "confidence": 1.0,
                    "local_person_proposal": {
                        "name": "Neris",
                        "role": "kıyı balıkçısı",
                        "appearance": "Yosun lekeli pelerinli, gümüş sakallı biri",
                        "reason": "Liman söylentilerini biliyor olabilir.",
                    },
                }, ensure_ascii=False),
            }
        }
