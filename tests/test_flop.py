import math
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from agent_autopilot import (  # noqa: E402
    MessageHistory,
    AutoPilot,
    pick_random_message,
    validate_interval_hours,
)
from agent_identity import AgentIdentity  # noqa: E402
from technocore_client import TechnocoreClient  # noqa: E402


class FakeResponse:
    status_code = 200
    text = "ok"


class CapturingSession:
    def __init__(self):
        self.urls = []

    def get(self, url, **kwargs):
        self.urls.append(url)
        return FakeResponse()


class AutoPilotHardeningTests(unittest.TestCase):
    def test_interval_validation_rejects_non_positive_non_finite_and_reversed_ranges(self):
        self.assertEqual(validate_interval_hours(1.0, 4.0), (3600, 14400))
        for values in ((0, 1), (-1, 1), (math.nan, 1), (1, math.inf), (4, 1)):
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    validate_interval_hours(*values)

    def test_message_selection_does_not_repeat_recent_template(self):
        recent = []
        selected_bases = set()
        for _ in range(10):
            message = pick_random_message(recent_messages=recent)
            selected_bases.add(message.split(" [", 1)[0])
            recent.append(message)
        self.assertEqual(len(selected_bases), 10)

    def test_message_history_survives_reload(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "autopilot_state.json"
            first = MessageHistory(path, max_entries=3)
            first.remember("first message")
            first.remember("second message")

            second = MessageHistory(path, max_entries=3)
            self.assertTrue(second.contains("first message"))
            self.assertTrue(second.contains("second message"))

    def test_signed_message_url_encodes_path_segments(self):
        client = TechnocoreClient(identity=AgentIdentity(), base_url="https://example.test")
        session = CapturingSession()
        client.session = session

        client.publish_did_note("agent/name", "description/with slash")
        client.post_signed_message("room/name", "text/with slash")

        self.assertIn("agent%2Fname", session.urls[0])
        self.assertIn("description%2Fwith%20slash", session.urls[0])
        self.assertIn("/r/room%2Fname/", session.urls[1])
        self.assertIn("text%2Fwith%20slash", session.urls[1])

    def test_run_once_handles_success_response_without_signature(self):
        with tempfile.TemporaryDirectory() as directory:
            daemon = AutoPilot.__new__(AutoPilot)
            daemon.room = "lobby"
            daemon.message_history = MessageHistory(Path(directory) / "state.json")
            daemon.client = Mock()
            daemon.client.post_signed_message.return_value = {"success": True, "nonce": 1}
            daemon.running = True

            self.assertTrue(daemon.run_once())


if __name__ == "__main__":
    unittest.main()
