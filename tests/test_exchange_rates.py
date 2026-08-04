from datetime import date, datetime
import unittest

from finance_briefing.exchange_rates import (
    ExchangeRate,
    exchange_rate_from_records,
    fetch_usd_krw,
    render_exchange_rate_markdown,
)


class ExchangeRateTest(unittest.TestCase):
    def test_fetch_requests_usd_krw_with_holiday_lookback(self):
        calls = []

        class FakeFrame:
            def reset_index(self):
                return self

            def to_dict(self, orientation):
                self.orientation = orientation
                return [{"Date": "2026-08-03", "Close": 1378.0}]

        def reader(*args):
            calls.append(args)
            return FakeFrame()

        rate = fetch_usd_krw(date(2026, 8, 4), reader=reader)

        self.assertEqual(calls, [("USD/KRW", "2026-07-21", "2026-08-05")])
        self.assertEqual(rate.trading_date, date(2026, 8, 3))

    def test_records_are_sorted_and_latest_two_closes_are_used(self):
        rate = exchange_rate_from_records(
            [
                {"Date": datetime(2026, 8, 4), "Close": 1380.5},
                {"Date": datetime(2026, 8, 1), "Close": 1375.0},
                {"Date": datetime(2026, 8, 3), "Close": 1378.0},
            ]
        )

        self.assertEqual(rate.trading_date, date(2026, 8, 4))
        self.assertEqual(rate.rate, 1380.5)
        self.assertEqual(rate.previous_rate, 1378.0)
        self.assertEqual(rate.change, 2.5)

    def test_empty_records_raise_a_clear_error(self):
        with self.assertRaisesRegex(ValueError, "no USD/KRW closing prices"):
            exchange_rate_from_records([])

    def test_markdown_contains_rate_direction_and_source_notice(self):
        markdown = render_exchange_rate_markdown(
            ExchangeRate(date(2026, 8, 4), 1380.5, 1378.0)
        )

        self.assertIn("미국 USD → 한국 KRW", markdown)
        self.assertIn("1 USD = 1,380.50 KRW", markdown)
        self.assertIn("▲ 2.50 (+0.18%)", markdown)
        self.assertIn("FinanceDataReader", markdown)


if __name__ == "__main__":
    unittest.main()
