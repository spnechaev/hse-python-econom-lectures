"""Отчёт магазина на списках и словарях. Запуск: python3 lesson12/store_lists.py"""

import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from math import ceil
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent / "data"
MONTHS = ("2026-01", "2026-02")
CHANNELS = ("поиск", "прямой", "соцсети")
METRICS = ("units", "revenue_kopecks", "cogs_kopecks", "gross_margin_kopecks",
           "ad_spend_kopecks", "after_ads_kopecks")


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return [
            {key: value.strip() for key, value in row.items()}
            for row in csv.DictReader(stream, delimiter=";")
        ]


def whole_number(text, minimum):
    """Вернуть целое число или None, если количество или цена некорректны."""
    try:
        number = Decimal(text)
    except InvalidOperation:
        return None
    if number.is_finite() and number >= minimum and number == number.to_integral_value():
        return int(number)
    return None


def reference_tables(data_dir):
    costs = {}
    for row in read_rows(data_dir / "products.csv"):
        product = row["product_id"]
        cost = whole_number(row["unit_cost_kopecks"], 0)
        if not product or product in costs or cost is None:
            raise ValueError(f"Проверьте код и стоимость товара {product!r}")
        costs[product] = cost

    advertising = {}
    for row in read_rows(data_dir / "advertising.csv"):
        key = (row["month"], row["channel"])
        spend = whole_number(row["ad_spend_kopecks"], 0)
        if key in advertising or spend is None:
            raise ValueError(f"Проверьте строку рекламы {key}")
        advertising[key] = spend
    if set(advertising) != {(m, c) for m in MONTHS for c in CHANNELS}:
        raise ValueError("Нужен один бюджет для каждого месяца и канала")
    return costs, advertising


def invalid_reason(row, counts, costs, units, price):
    event_id = row["event_id"]
    if event_id and counts[event_id] > 1:
        return "conflicting_event_id"
    if not all(row[field] for field in ("event_id", "order_id", "product_id")):
        return "invalid_identifier"
    if row["event"] not in ("sale", "return", "cancelled"):
        return "invalid_event"
    if row["channel"] not in CHANNELS:
        return "invalid_channel"
    try:
        day = date.fromisoformat(row["date"])
    except ValueError:
        return "invalid_date"
    if day.isoformat() != row["date"]:
        return "invalid_date"
    if units is None:
        return "invalid_units"
    if price is None:
        return "invalid_price"
    if row["product_id"] not in costs:
        return "unknown_product"
    return None


def prepare_events(raw, costs):
    seen = set()
    repeats = []
    unique = []
    counts = {}
    for line, row in enumerate(raw, start=2):
        fields = tuple(row.values())  # Все строки пришли из одного CSV в порядке его столбцов.
        if fields in seen:
            repeats.append(line)
            continue
        seen.add(fields)
        unique.append((line, row))
        event_id = row["event_id"]
        counts[event_id] = counts.get(event_id, 0) + 1

    financial = []
    rejected = []
    cancelled = 0
    for line, row in unique:
        units = whole_number(row["units"], 1)
        price = whole_number(row["unit_price_kopecks"], 0)
        reason = invalid_reason(row, counts, costs, units, price)
        if reason:
            rejected.append({"source_row": line, "event_id": row["event_id"], "reason": reason})
        elif row["event"] == "cancelled":
            cancelled += 1
        else:
            financial.append({**row, "units": units, "unit_price_kopecks": price})
    return financial, rejected, repeats, cancelled


def build_report(data_dir=DATA_DIR):
    costs, advertising = reference_tables(data_dir)
    raw = read_rows(data_dir / "transactions.csv")
    events, rejected, repeats, cancelled = prepare_events(raw, costs)

    # Даже у канала без продаж уже есть строка для его рекламного расхода.
    by_channel = {}
    for (month, channel), spend in sorted(advertising.items()):
        totals = dict.fromkeys(METRICS, 0)
        totals.update(month=month, channel=channel, ad_spend_kopecks=spend)
        by_channel[month, channel] = totals

    sale_units = dict.fromkeys(MONTHS, 0)
    sale_revenue = dict.fromkeys(MONTHS, 0)
    for event in events:
        month = event["date"][:7]
        key = (month, event["channel"])
        if key not in by_channel:
            raise ValueError(f"Неизвестны расходы на рекламу для {key}")
        units = event["units"]
        price = event["unit_price_kopecks"]
        if event["event"] == "return":
            units = -units
        else:
            sale_units[month] += units
            sale_revenue[month] += units * price
        totals = by_channel[key]
        totals["units"] += units
        totals["revenue_kopecks"] += units * price
        totals["cogs_kopecks"] += units * costs[event["product_id"]]

    by_month = {}
    for totals in by_channel.values():
        margin = totals["revenue_kopecks"] - totals["cogs_kopecks"]
        totals["gross_margin_kopecks"] = margin
        totals["after_ads_kopecks"] = margin - totals["ad_spend_kopecks"]

        month = totals["month"]
        if month not in by_month:
            by_month[month] = {"month": month, **dict.fromkeys(METRICS, 0)}
        for field in METRICS:
            by_month[month][field] += totals[field]

    return {
        "by_month_channel": list(by_channel.values()),
        "monthly": list(by_month.values()),
        "weighted_price_kopecks": {
            month: sale_revenue[month] / units if units else None
            for month, units in sale_units.items()
        },
        "exact_duplicate_source_rows": repeats,
        "rejected": rejected,
        "cancelled_rows": cancelled,
    }


if __name__ == "__main__":
    report = build_report()
    print("Месяц | Выручка, ₽ | Стоимость товара, ₽ | Реклама, ₽ | Осталось, ₽")
    for row in report["monthly"]:
        print(row["month"], row["revenue_kopecks"] / 100, row["cogs_kopecks"] / 100,
              row["ad_spend_kopecks"] / 100, row["after_ads_kopecks"] / 100, sep=" | ")

    cost = 320
    base_price, sale_price = 400, 360
    base_units, proposed_units = 100, 130
    print("Цена кабеля, ₽ | Количество | После закупки, ₽")
    for price in [base_price, sale_price]:
        for units in [base_units, proposed_units]:
            print(price, units, (price - cost) * units, sep=" | ")
    baseline = (base_price - cost) * base_units
    if sale_price <= cost:
        print("При такой цене продажа кабеля не даёт положительного остатка после закупки.")
    else:
        target_units = ceil(baseline / (sale_price - cost))
        print(f"При цене {sale_price} ₽ для прежнего остатка нужно кабелей: {target_units}")
