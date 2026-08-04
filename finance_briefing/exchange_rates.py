"""Retrieve and format the USD/KRW basic exchange rate."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any, Callable, Iterable, Mapping


USD_KRW_SYMBOL = "USD/KRW"


@dataclass(frozen=True)
class ExchangeRate:
    """The latest USD/KRW close and its change from the prior close."""

    trading_date: date
    rate: float
    previous_rate: float | None

    @property
    def change(self) -> float | None:
        return None if self.previous_rate is None else self.rate - self.previous_rate

    @property
    def change_percent(self) -> float | None:
        if not self.previous_rate:
            return None
        return self.change / self.previous_rate * 100


def _to_date(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def exchange_rate_from_records(records: Iterable[Mapping[str, Any]]) -> ExchangeRate:
    """Build an exchange rate from FinanceDataReader-style records."""

    observations: list[tuple[date, float]] = []
    for record in records:
        raw_date = record.get("Date", record.get("date", record.get("index")))
        raw_close = record.get("Close", record.get("close"))
        if raw_date is None or raw_close is None:
            continue
        observations.append((_to_date(raw_date), float(raw_close)))

    observations.sort(key=lambda observation: observation[0])
    if not observations:
        raise ValueError("FinanceDataReader returned no USD/KRW closing prices")

    latest_date, latest_rate = observations[-1]
    previous_rate = observations[-2][1] if len(observations) > 1 else None
    return ExchangeRate(latest_date, latest_rate, previous_rate)


def fetch_usd_krw(
    as_of: date | None = None,
    *,
    reader: Callable[..., Any] | None = None,
) -> ExchangeRate:
    """Fetch the latest USD/KRW close on or before ``as_of``."""

    as_of = as_of or date.today()
    if reader is None:
        import FinanceDataReader as fdr

        reader = fdr.DataReader

    # The wider range covers weekends and consecutive market holidays. The end
    # date is advanced because data providers commonly treat it as exclusive.
    frame = reader(
        USD_KRW_SYMBOL,
        (as_of - timedelta(days=14)).isoformat(),
        (as_of + timedelta(days=1)).isoformat(),
    )
    records = frame.reset_index().to_dict("records")
    return exchange_rate_from_records(records)


def render_exchange_rate_markdown(rate: ExchangeRate) -> str:
    """Render a compact Korean briefing section for an exchange rate."""

    if rate.change is None or rate.change_percent is None:
        change_text = "비교 데이터 없음"
    else:
        marker = "▲" if rate.change > 0 else "▼" if rate.change < 0 else "-"
        change_text = f"{marker} {abs(rate.change):,.2f} ({rate.change_percent:+.2f}%)"

    return "\n".join(
        (
            "### 환율",
            "",
            "| 구분 | 매매기준율 | 전일 대비 | 기준일 |",
            "| --- | ---: | ---: | --- |",
            f"| 미국 USD → 한국 KRW | 1 USD = {rate.rate:,.2f} KRW "
            f"| {change_text} | {rate.trading_date.isoformat()} |",
            "",
            "> FinanceDataReader의 USD/KRW 종가 기준이며 실제 은행 고시 환율과 다를 수 있습니다.",
        )
    )
