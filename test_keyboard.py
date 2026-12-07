"""Run: uv run python -m unittest  (no keyboard needed)"""
import unittest
from datetime import datetime

import app
import keyboard


class Packet(unittest.TestCase):
    def test_time_layout(self):
        p = keyboard.time_packet(datetime(2026, 12, 7, 10, 20, 30))
        self.assertEqual(len(p), 64)
        self.assertEqual(p[:15].hex(), "28000000000000d707ea0c070a141e")
        self.assertEqual(p[15:], bytes(49))


class Api(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()

    def test_rejects_non_json(self):  # blocks cross-site form posts
        self.assertEqual(self.client.post("/api/clock", data="x").status_code, 415)

    def test_index(self):
        self.assertEqual(self.client.get("/").status_code, 200)


if __name__ == "__main__":
    unittest.main()
