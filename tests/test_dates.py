"""Due offsets turn into the dates and labels the Plan shows."""

import datetime as dt
import unittest

from gen import dates

R = dt.date(2026, 12, 16)  # v1.38, a Wednesday


class DueOffsets(unittest.TestCase):
    def test_plain_offsets(self):
        self.assertEqual(dates.due("R", R)["label"], "Wed 16 Dec")
        self.assertEqual(dates.due("R-7", R)["label"], "Wed 9 Dec")
        self.assertEqual(dates.due("R+14", R)["date"], dt.date(2026, 12, 30))

    def test_aoe_shows_the_utc_deadline(self):
        self.assertEqual(dates.due("R-2 AoE", R)["label"], "Mon 14 Dec AoE (Tue 15 Dec, 12:00 UTC)")

    def test_freeze_is_24h_before_the_cut(self):
        self.assertEqual(dates.due("R-1 cut-24h", R, "16:00")["label"], "Tue 15 Dec, 16:00 UTC")
        self.assertEqual(dates.due("R-1 cut-24h", R)["label"], "Tue 15 Dec, 24h before the cut")

    def test_timed_tasks_sort_after_untimed_ones_on_the_same_day(self):
        self.assertLess(dates.due("R-2", R)["sort"], dates.due("R-2 AoE", R)["sort"])
        self.assertLess(dates.due("R-2 AoE", R)["sort"], dates.due("R-1", R)["sort"])

    def test_phases(self):
        self.assertEqual([dates.phase(o) for o in ("R-2", "R-1 cut-24h", "R", "R+1")],
                         ["before", "day-before", "release-day", "after"])

    def test_bad_offset_is_rejected(self):
        for bad in ("D-2", "R - 2", "R-2 UTC", ""):
            with self.assertRaises(ValueError):
                dates.parse(bad)


if __name__ == "__main__":
    unittest.main()
