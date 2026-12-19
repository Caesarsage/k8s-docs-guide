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
        self.assertEqual([dates.phase(o) for o in ("start+7", "placeholder AoE", "code-freeze-10", "docs-freeze-3")],
                         ["early", "middle", "middle", "late"])

    def test_bad_offset_is_rejected(self):
        for bad in ("D-2", "R - 2", "R-2 UTC", "", "thaw+1", "docs-freeze - 7"):
            with self.assertRaises(ValueError):
                dates.parse(bad)


KEY = {"docs-freeze": dt.date(2026, 12, 3), "placeholder": dt.date(2026, 10, 29)}


class KeyDates(unittest.TestCase):
    def test_offsets_count_from_the_key_date(self):
        self.assertEqual(dates.due("docs-freeze-7", R, key_dates=KEY)["label"], "Thu 26 Nov")
        self.assertEqual(dates.due("placeholder AoE", R, key_dates=KEY)["label"],
                         "Thu 29 Oct AoE (Fri 30 Oct, 12:00 UTC)")

    def test_a_missing_key_date_is_estimated_and_marked(self):
        d = dates.due("code-freeze", R, key_dates=KEY)
        self.assertTrue(d["estimated"])
        self.assertEqual(d["label"], "~Mon 16 Nov")
        self.assertFalse(dates.due("docs-freeze", R, key_dates=KEY)["estimated"])
        self.assertFalse(dates.due("R-2", R)["estimated"])

    def test_tasks_from_different_key_dates_sort_by_date(self):
        order = ["start+7", "placeholder-7", "docs-freeze", "R-7", "R"]
        got = sorted(reversed(order), key=lambda o: dates.due(o, R, key_dates=KEY)["sort"])
        self.assertEqual(got, order)

    def test_a_repeating_task_shows_its_first_and_last_dates(self):
        task = {"due": "start+11", "repeats": "Weekly", "until": "R-5"}
        d = dates.due_for(task, R, key_dates={"start": dt.date(2026, 8, 31)})
        self.assertEqual(d["label"], "Weekly, Fri 11 Sep to Fri 11 Dec")
        self.assertEqual(d["date"], dt.date(2026, 9, 11))
        self.assertTrue(dates.due_for(task, R)["label"].startswith("~Weekly, "))


if __name__ == "__main__":
    unittest.main()
