"""Подготовка трёх учебных выгрузок по правилам из data/README.md."""

from pathlib import Path

import pandas as pd


DATA_DIR = Path(__file__).resolve().parent / "data"
MONTHS = ("2026-01", "2026-02")
CHANNELS = ("поиск", "соцсети", "прямой")


def _read_reference(name, amount_column):
    table = pd.read_csv(
        DATA_DIR / name, sep=";", encoding="utf-8-sig",
        dtype="string", keep_default_na=False,
    )
    table = table.apply(lambda column: column.str.strip())
    amounts = pd.to_numeric(table[amount_column], errors="raise")
    if amounts.isna().any() or ((amounts < 0) | (amounts % 1 != 0)).any():
        raise ValueError(f"{name}: {amount_column} должен содержать целые неотрицательные суммы")
    table[amount_column] = amounts.astype("Int64")
    return table


def read_reference_tables():
    """Прочитать справочник товаров и полный список бюджетов за два месяца."""
    products = _read_reference("products.csv", "unit_cost_kopecks")
    ids = products["product_id"]
    if ids.eq("").any() or not ids.is_unique:
        raise ValueError("В справочнике нужны непустые уникальные коды товаров")

    advertising = _read_reference("advertising.csv", "ad_spend_kopecks")
    keys = ["month", "channel"]
    required = {(month, channel) for month in MONTHS for channel in CHANNELS}
    actual = set(advertising[keys].itertuples(index=False, name=None))
    if advertising.duplicated(keys).any() or actual != required:
        raise ValueError("Для каждого месяца и канала нужна ровно одна строка рекламы")
    return products, advertising


def prepare_events(raw, products):
    """Вернуть проверенные события (включая отмены), журнал отказов и число повторов."""
    normalized = raw.reset_index(drop=True).apply(lambda column: column.str.strip())
    rows = normalized.drop_duplicates().replace("", pd.NA).copy()
    repeats = len(raw) - len(rows)
    rows["source_row"] = rows.index + 2  # Заголовок CSV занимает первую строку.

    dates = pd.to_datetime(rows["date"], format="%Y-%m-%d", errors="coerce")
    units = pd.to_numeric(rows["units"], errors="coerce")
    prices = pd.to_numeric(rows["unit_price_kopecks"], errors="coerce")
    date_ok = rows["date"].str.fullmatch(r"\d{4}-\d{2}-\d{2}", na=False) & dates.notna()
    ids = rows["event_id"]
    checks = [
        ("conflicting_event_id", ids.notna() & ids.duplicated(keep=False)),
        ("invalid_identifier", rows[["event_id", "order_id", "product_id"]].isna().any(axis=1)),
        ("invalid_event", ~rows["event"].isin(["sale", "return", "cancelled"])),
        ("invalid_channel", ~rows["channel"].isin(CHANNELS)),
        ("invalid_date", ~date_ok),
        ("invalid_units", units.isna() | (units <= 0) | (units % 1 != 0)),
        ("invalid_price", prices.isna() | (prices < 0) | (prices % 1 != 0)),
        ("unknown_product", ~rows["product_id"].isin(products["product_id"])),
    ]
    reason = pd.Series(pd.NA, index=rows.index, dtype="string")
    for label, invalid in checks:
        reason.loc[reason.isna() & invalid] = label
    rejected = rows.loc[reason.notna(), ["source_row", "event_id"]].copy()
    rejected["reason"] = reason.loc[rejected.index]

    accepted = rows.loc[reason.isna()].copy()
    accepted["date"] = dates.loc[accepted.index]
    accepted["month"] = accepted["date"].dt.strftime("%Y-%m")
    accepted["units"] = units.loc[accepted.index].astype("Int64")
    accepted["unit_price_kopecks"] = prices.loc[accepted.index].astype("Int64")
    return accepted, rejected, repeats
