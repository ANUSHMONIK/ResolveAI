import os
import sqlite3
import tempfile
import unittest

from contextlib import closing

from database import (
    initialize_database,
    save_ticket,
    get_ticket_status
)


class TestDatabase(unittest.TestCase):

    def setUp(self):

        original_folder = os.getcwd()

        self.temp_folder = tempfile.TemporaryDirectory()

        self.addCleanup(self.temp_folder.cleanup)
        self.addCleanup(os.chdir, original_folder)

        os.chdir(self.temp_folder.name)

        initialize_database()

    def get_priorities(self):

        with closing(sqlite3.connect("resolveai.db")) as conn:

            return dict(
                conn.execute(
                    "SELECT ticket_id, priority FROM tickets"
                ).fetchall()
            )

    def test_ticket_status(self):

        save_ticket("RI-A00001", "VPN failed", "Open", "vpn")

        self.assertEqual(
            get_ticket_status("RI-A00001"),
            "Open"
        )

    def test_normal_priority(self):

        save_ticket("RI-A00001", "VPN failed", "Open", "vpn")
        save_ticket("RI-A00002", "VPN disconnected", "Open", "vpn")

        priorities = self.get_priorities()

        self.assertEqual(priorities["RI-A00001"], "Normal")
        self.assertEqual(priorities["RI-A00002"], "Normal")

    def test_repeated_incident_escalation(self):

        save_ticket("RI-A00001", "VPN failed", "Open", "vpn")
        save_ticket("RI-A00002", "VPN disconnected", "Open", "vpn")

        result = save_ticket(
            "RI-A00003",
            "Cannot connect to VPN",
            "Open",
            "vpn"
        )

        self.assertEqual(result["priority"], "High")

        priorities = self.get_priorities()

        self.assertTrue(
            all(p == "High" for p in priorities.values())
        )

    def test_unrelated_issues(self):

        save_ticket("RI-A00001", "VPN failed", "Open", "vpn")
        save_ticket("RI-A00002", "WiFi failed", "Open", "wifi")
        save_ticket("RI-A00003", "Inbox failed", "Open", "email")

        priorities = self.get_priorities()

        self.assertTrue(
            all(p == "Normal" for p in priorities.values())
        )

    def test_old_incidents_excluded(self):

        save_ticket("RI-A00001", "VPN failed", "Open", "vpn")
        save_ticket("RI-A00002", "VPN disconnected", "Open", "vpn")

        with closing(sqlite3.connect("resolveai.db")) as conn:

            conn.execute(
                """
                UPDATE tickets
                SET created_at = datetime('now', '-31 minutes')
                """
            )

            conn.commit()

        result = save_ticket(
            "RI-A00003",
            "VPN connection failed",
            "Open",
            "vpn"
        )

        self.assertEqual(result["priority"], "Normal")


if __name__ == "__main__":
    unittest.main(verbosity=2)