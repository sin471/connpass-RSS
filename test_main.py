import unittest
from datetime import datetime, timezone
from unittest.mock import patch

import main


class GenerateRssTest(unittest.TestCase):
    def assert_only_event_added(self, events, expected):
        with (
            patch("main.fetch_content", return_value={"events": events}),
            patch("main.datetime.datetime", wraps=datetime) as clock,
            patch("main.ffeed.FeedGenerator") as feed,
            patch("main.add_entry") as add_entry,
        ):
            clock.now.return_value = datetime(2026, 12, 26, 15, tzinfo=timezone.utc)
            count = main.generate_rss_for_prefecture("tokyo", "東京")

        self.assertEqual(count, 1)
        add_entry.assert_called_once_with(feed.return_value, expected)

    def test_only_events_after_current_time_are_added(self):
        # UTC の 15 時は日本時間で翌日の 0 時。
        future = {"started_at": "2026-12-27T00:00:01+09:00"}
        events = [
            {"started_at": "2026-12-26T23:59:59+09:00"},
            {"started_at": "2026-12-27T00:00:00+09:00"},
            future,
        ]
        self.assert_only_event_added(events, future)

    def test_unusable_start_times_do_not_block_later_events(self):
        future = {"started_at": "2026-12-26T15:00:01Z"}
        events = [
            {},
            {"started_at": None},
            {"started_at": "invalid"},
            {"started_at": "2026-12-27T00:00:01"},
            future,
        ]
        self.assert_only_event_added(events, future)
