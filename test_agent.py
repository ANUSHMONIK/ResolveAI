import unittest
from unittest.mock import patch

from voice_agent import VoiceSession


class TestVoiceAgent(unittest.TestCase):

    @patch("voice_agent.classify_problem", return_value="vpn")
    def test_issue_classification(self, mock_ai):

        agent = VoiceSession()

        reply = agent.reply("My VPN is not working")

        self.assertIn("VPN", reply)
        self.assertEqual(agent.stage, "resolved")


    @patch("voice_agent.classify_problem", return_value="wifi")
    def test_resolved_issue(self, mock_ai):

        agent = VoiceSession()

        agent.reply("My WiFi is not working")
        reply = agent.reply("Yes, it works now")

        self.assertIn("Glad", reply)
        self.assertEqual(agent.stage, "issue")


    @patch("voice_agent.classify_problem", return_value="email")
    @patch("voice_agent.save_ticket")
    def test_ticket_creation(self, mock_save, mock_ai):

        mock_save.return_value = {"priority": "Normal"}

        agent = VoiceSession()

        agent.reply("I cannot access my inbox")
        agent.reply("No, it still doesn't work")

        reply = agent.reply("Yes, please create a ticket")

        self.assertIn("Ticket created", reply)
        mock_save.assert_called_once()


    @patch("voice_agent.classify_problem", return_value="vpn")
    @patch("voice_agent.save_ticket")
    def test_priority_escalation(self, mock_save, mock_ai):

        mock_save.return_value = {"priority": "High"}

        agent = VoiceSession()

        agent.reply("VPN connection failed")
        agent.reply("No")

        reply = agent.reply("Yes")

        self.assertIn("priority review", reply)


    @patch("voice_agent.get_ticket_status", return_value="Open")
    def test_ticket_tracking(self, mock_status):

        agent = VoiceSession()

        agent.reply("Check my ticket status")
        reply = agent.reply("RI-ABC123")

        self.assertIn("Open", reply)
        mock_status.assert_called_once_with("RI-ABC123")


    @patch("voice_agent.classify_problem", return_value="wifi")
    @patch("voice_agent.save_ticket")
    def test_ticket_rejection(self, mock_save, mock_ai):

        agent = VoiceSession()

        agent.reply("WiFi is not working")
        agent.reply("No")

        reply = agent.reply("No, don't create a ticket")

        self.assertIn("No ticket created", reply)
        mock_save.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)