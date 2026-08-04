#!/usr/bin/env python3
"""Print the USD/KRW section used by the daily briefing issue."""

from __future__ import annotations

import argparse
from datetime import date

from finance_briefing.exchange_rates import fetch_usd_krw, render_exchange_rate_markdown


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    print(render_exchange_rate_markdown(fetch_usd_krw(args.date)))


if __name__ == "__main__":
    main()
