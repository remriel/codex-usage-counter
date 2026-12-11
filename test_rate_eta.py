"""Forecast regressions using synthetic allowance readings, never account data."""
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

import codex_usage_counter as app


class RateEtaTests(unittest.TestCase):
    def history(self):
        history = app.UsageHistory.__new__(app.UsageHistory)
        history.points = []
        return history

    def points(self, count=100):
        return [dict(timestamp=100000 + i * 60, used_percent=min(i, 20),
                     resets_at=200000) for i in range(count)]

    def test_idle_window_is_exactly_zero(self):
        self.assertEqual(self.history().rate_series(2, self.points())[-1]['rate_per_hour'], 0)

    def test_rate_does_not_depend_on_chart_context(self):
        points = self.points(55)
        full = self.history().rate_series(2, points)[-1]['rate_per_hour']
        short = self.history().rate_series(1, points[-46:])[-1]['rate_per_hour']
        self.assertAlmostEqual(full, short, places=10)

    def test_gap_restarts_collection(self):
        points = self.points(4)
        points.append(dict(timestamp=101000, used_percent=30, resets_at=200000))
        self.assertLess(self.history().rate_series(1, points)[-1]['timestamp'], 101000)

    def test_correction_restarts_collection(self):
        points = self.points(4)
        points.append(dict(timestamp=100240, used_percent=1, resets_at=200000))
        self.assertLess(self.history().rate_series(1, points)[-1]['timestamp'], 100240)

    def test_constant_rate_and_independent_windows(self):
        points = [dict(timestamp=100000+i*60, used_percent=10+i/10,
                       five_hour_used_percent=20+i/2, resets_at=200000,
                       five_hour_resets_at=110000 if i < 10 else 120000)
                  for i in range(11)]
        history = self.history()
        self.assertAlmostEqual(history.rate_series(1, points)[-1]['rate_per_hour'], 6)
        five = history.rate_series(1, points, 'five_hour_used_percent')
        self.assertAlmostEqual(five[-1]['rate_per_hour'], 30)
        self.assertEqual(five[-1]['timestamp'], points[-2]['timestamp'])

    def test_expired_reset_never_forecasts_old_allowance(self):
        self.assertEqual(app.UsageApp._format_eta(50, 10, 999, 1000), 'awaiting reset')
        self.assertEqual(app.UsageApp._format_eta(100, 10, 1000, 1000), 'awaiting reset')

    def test_eta_validation_and_reset_boundary(self):
        self.assertEqual(app.UsageApp._format_eta(-1, 10, None, 1000), 'n/a')
        self.assertEqual(app.UsageApp._format_eta(50, 10, 19000, 1000), 'after reset')
        self.assertEqual(app.UsageApp._format_eta(50, 10, 20000, 1000), '5.0h')
        self.assertEqual(app.UsageApp._format_eta(99.9, 60, None, 1000), '<1m')

    def test_current_rate_rejects_old_samples(self):
        counter = app.UsageApp.__new__(app.UsageApp)
        counter.history = self.history()
        counter.history.points = self.points(4)
        with patch.object(app.time, 'time', return_value=101000):
            self.assertIsNone(counter._current_rate())

    def test_credit_burn_and_eta_are_in_credits_not_percent(self):
        points = [dict(timestamp=100000+i*60, used_percent=100,
                       credits_remaining=500-i*2, resets_at=200000 if i < 5 else 300000)
                  for i in range(11)]
        rate = self.history().rate_series(1, points, 'credits_remaining')[-1]['rate_per_hour']
        self.assertAlmostEqual(rate, 120)
        self.assertEqual(app.UsageApp._format_credit_eta('480', rate), '4.0h')

    def test_credit_topup_and_unavailable_readings_restart_collection(self):
        points = [dict(timestamp=100000+i*60, used_percent=100, credits_remaining=100-i)
                  for i in range(4)]
        for end in (dict(credits_remaining=150), {}):
            with self.subTest(end=end):
                extra = [dict(timestamp=100240, used_percent=100, **end),
                         dict(timestamp=100300, used_percent=100, credits_remaining=149)]
                rates = self.history().rate_series(1, points+extra, 'credits_remaining')
                if end:
                    self.assertAlmostEqual(rates[-1]['rate_per_hour'], 60)
                    self.assertGreater(rates[-1]['segment'], 0)
                else:
                    self.assertEqual(rates[-1]['timestamp'], 100180)

    def test_credit_states(self):
        for balance, rate, expected in [('0', None, 'now'), ('Unlimited', None, 'Unlimited'),
                                        (None, 5, 'Unavailable'), ('-1', 5, 'Unavailable'),
                                        ('100', None, 'Collecting'), ('100', 0, 'No burn'),
                                        ('0.1', 60, '<1m')]:
            with self.subTest(balance=balance, rate=rate):
                self.assertEqual(app.UsageApp._format_credit_eta(balance, rate), expected)

    def test_credit_history_roundtrip_preserves_same_minute_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'history.json'
            history = app.UsageHistory(path)
            with patch.object(app.time, 'time', return_value=100080):
                for stamp, balance in [(100020, '125.005'), (100035, '124.005'), (100080, '123.005')]:
                    history.record(app.UsageSnapshot(timestamp=stamp, used_percent=100, credits_remaining=balance))
            loaded = app.UsageHistory(path)
            self.assertEqual([p['credits_remaining'] for p in loaded.points], [125.005, 124.005, 123.005])


if __name__ == '__main__':
    unittest.main()
