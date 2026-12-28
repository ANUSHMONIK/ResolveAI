
import unittest
from unittest.mock import patch
import uuid

from voice_agent import (
    normalize_ticket_id,
    spell_ticket_id,
    VoiceSession
)


class TestTicketVoice(unittest.TestCase):

    def test_normal_ticket_id(self):
        self.assertEqual(
            normalize_ticket_id("RI-30635B"),
            "RI-30635B"
        )

    def test_spaced_ticket_id(self):
        self.assertEqual(
            normalize_ticket_id("R I 3 0 6 3 5 B"),
            "RI-30635B"
        )

    def test_spoken_ticket_id(self):
        self.assertEqual(
            normalize_ticket_id(
                "R I three zero six three five bee"
            ),
            "RI-30635B"
        )

    def test_phonetic_ticket_id(self):
        self.assertEqual(
            normalize_ticket_id(
                "R I three zero six three five Bravo"
            ),
            "RI-30635B"
        )

    def test_invalid_ticket_id(self):
        self.assertIsNone(
            normalize_ticket_id("RI-123")
        )

        self.assertIsNone(
            normalize_ticket_id("RI-12345Z")
        )

    def test_spoken_tracking(self):

        agent = VoiceSession()

        agent.reply("What is my ticket status?")

        with patch(
            "voice_agent.get_ticket_status",
            return_value="Resolved"
        ) as lookup:

            response = agent.reply(
                "R I three zero six three five Bravo"
            )

            lookup.assert_called_once_with("RI-30635B")

            self.assertEqual(
                response,
                "Your ticket status is Resolved."
            )

    def test_spoken_reference(self):

        self.assertEqual(
            spell_ticket_id("RI-30635B"),
            "R I, three, zero, six, three, five, Bravo"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
