#!/usr/bin/env python3
"""Testy integracyjne i jednostkowe dla POCO Rój Studio."""

import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

os.environ["POCO_ROJ_QUIET"] = "1"

import app  # noqa: E402


class PocoRojTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "test_poco_roj.db"
        self.server = app.create_server(host="127.0.0.1", port=0, db_path=self.db_path)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.port}"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.tmp_dir.cleanup()

    def request(self, method: str, path: str, body: dict | None = None) -> tuple[int, dict | str]:
        data = None if body is None else json.dumps(body).encode("utf-8")
        headers = {"Content-Type": "application/json"} if body is not None else {}
        req = urllib.request.Request(f"{self.base}{path}", data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                raw = resp.read().decode("utf-8")
                if "application/json" in resp.headers.get("Content-Type", ""):
                    return resp.status, json.loads(raw)
                return resp.status, raw
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8")
            return exc.code, json.loads(raw)

    def test_index_and_health(self) -> None:
        code, html = self.request("GET", "/")
        self.assertEqual(code, 200)
        self.assertIn("POCO Rój Studio", html)

        code, health = self.request("GET", "/api/health")
        self.assertEqual(code, 200)
        self.assertEqual(health["status"], "ok")
        self.assertGreaterEqual(health["character_count"], 3)

    def test_character_age_guard_and_crud(self) -> None:
        code, err = self.request("POST", "/api/characters", {"name": "Test", "age": 17})
        self.assertEqual(code, 400)
        self.assertIn("18", err["error"])

        payload = {
            "name": "Weronika",
            "age": 24,
            "style": "glamour",
            "tagline": "Projektantka wnętrz z Gdańska",
            "appearance": {"hair_color": "#221111", "eye_color": "#336699"},
            "personality": {
                "archetype": "czuła i zabawna",
                "interests": ["architektura", "kawa"],
                "traits": {"warmth": 90, "humor": 85},
            },
        }
        code, created = self.request("POST", "/api/characters", payload)
        self.assertEqual(code, 201)
        cid = created["character"]["id"]
        self.assertEqual(created["character"]["name"], "Weronika")

        code, updated = self.request("PUT", f"/api/characters/{cid}", {"name": "Weronika AI", "age": 25})
        self.assertEqual(code, 200)
        self.assertEqual(updated["character"]["name"], "Weronika AI")
        self.assertEqual(updated["character"]["age"], 25)

        code, cloned = self.request("POST", f"/api/characters/{cid}/clone", {})
        self.assertEqual(code, 201)
        clone_id = cloned["character"]["id"]
        self.assertIn("Kopia", cloned["character"]["name"])

        code, card = self.request("GET", f"/api/characters/{cid}/export")
        self.assertEqual(code, 200)
        self.assertEqual(card["spec"], "poco-roj-card-v1")

        code, imported = self.request("POST", "/api/characters/import", card)
        self.assertEqual(code, 201)
        imp_id = imported["character"]["id"]

        for del_id in (cid, clone_id, imp_id):
            dcode, _ = self.request("DELETE", f"/api/characters/{del_id}")
            self.assertEqual(dcode, 200)

    def test_chat_memories_gallery_and_reset(self) -> None:
        code, chars = self.request("GET", "/api/characters")
        self.assertEqual(code, 200)
        cid = chars["characters"][0]["id"]

        code, reply = self.request(
            "POST",
            f"/api/characters/{cid}/chat",
            {"message": "Hej piękna! Mam na imię Michał i lubię nocne wyścigi."},
        )
        self.assertEqual(code, 200)
        self.assertTrue(reply["assistant_message"]["content"])
        self.assertGreaterEqual(len(reply["new_memories"]), 1)

        code, mems = self.request("GET", f"/api/characters/{cid}/memories")
        self.assertEqual(code, 200)
        self.assertTrue(any("Michał" in m["fact"] for m in mems["memories"]))

        code, added_mem = self.request(
            "POST",
            f"/api/characters/{cid}/memories",
            {"fact": "Pije czarną kawę bez cukru", "category": "preferencje", "importance": 4},
        )
        self.assertEqual(code, 201)
        mem_id = added_mem["memory"]["id"]

        code, _ = self.request("DELETE", f"/api/memories/{mem_id}")
        self.assertEqual(code, 200)

        code, gitem = self.request(
            "POST",
            f"/api/characters/{cid}/gallery",
            {"title": "Nocny Kraków", "prompt": "Ciepłe światła kawiarni"},
        )
        self.assertEqual(code, 201)
        self.assertTrue(gitem["item"]["image_data"].startswith("data:image/svg+xml"))
        code, _ = self.request("DELETE", f"/api/gallery/{gitem['item']['id']}")
        self.assertEqual(code, 200)

        code, reset_res = self.request("DELETE", f"/api/characters/{cid}/messages")
        self.assertEqual(code, 200)
        self.assertEqual(len(reset_res["messages"]), 1)

    def test_backends_secret_masking_and_swarm(self) -> None:
        code, upd = self.request(
            "PUT",
            "/api/backends/openai-compat",
            {
                "name": "Chmura API",
                "kind": "openai",
                "base_url": "https://api.openai.com/v1",
                "model": "gpt-4o-mini",
                "api_key": "sk-secret-value-9876",
                "is_enabled": False,
            },
        )
        self.assertEqual(code, 200)
        self.assertTrue(upd["backend"]["api_key_configured"])
        self.assertNotIn("9876-secret", upd["backend"]["api_key_masked"])
        self.assertEqual(upd["backend"]["api_key_masked"], "sk-...9876")

        # Update without wiping masked key
        code, upd2 = self.request(
            "PUT",
            "/api/backends/openai-compat",
            {
                "name": "Chmura API",
                "kind": "openai",
                "base_url": "https://api.openai.com/v1",
                "model": "gpt-4o-mini",
                "api_key": "sk-...9876",
                "is_enabled": False,
            },
        )
        self.assertEqual(code, 200)
        self.assertTrue(upd2["backend"]["api_key_configured"])

        code, chars = self.request("GET", "/api/characters")
        cids = [c["id"] for c in chars["characters"][:2]]
        code, swarm = self.request("POST", "/api/swarm/discuss", {"character_ids": cids, "topic": "Gdzie idziemy na kolację?"})
        self.assertEqual(code, 200)
        self.assertEqual(len(swarm["responses"]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
