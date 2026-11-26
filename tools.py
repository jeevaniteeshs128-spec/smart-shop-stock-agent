import csv
import math
from pathlib import Path
from typing import Any

from langchain_core.tools import tool

DATA_PATH = Path(__file__).resolve().parent / "data" / "stock.csv"
REQUIRED_COLUMNS = {
    "item",
    "category",
    "quantity",
    "daily_sales",
    "supplier",
    "reorder_level",
    "unit_price",
}


def _read_inventory() -> list[dict[str, Any]]:
    try:
        with DATA_PATH.open("r", encoding="utf-8-sig", newline="") as stock_file:
            reader = csv.DictReader(stock_file)
            if reader.fieldnames is None or not REQUIRED_COLUMNS.issubset(reader.fieldnames):
                raise ValueError("The inventory CSV is missing one or more required columns.")

            rows = list(reader)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Inventory file not found at {DATA_PATH}.") from exc
    except csv.Error as exc:
        raise ValueError(f"Could not parse the inventory CSV: {exc}") from exc

    if not rows:
        raise ValueError("The inventory CSV contains no products.")

    for row_number, row in enumerate(rows, start=2):
        if any(
            not isinstance(row.get(column), str) or not row[column].strip()
            for column in REQUIRED_COLUMNS
        ):
            raise ValueError(f"Missing inventory data on CSV row {row_number}.")
        try:
            row["quantity"] = int(row["quantity"])
            row["daily_sales"] = float(row["daily_sales"])
            row["reorder_level"] = int(row["reorder_level"])
            row["unit_price"] = float(row["unit_price"])
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid numeric inventory value on CSV row {row_number}.") from exc
        if row["quantity"] < 0 or row["daily_sales"] < 0 or row["reorder_level"] < 0:
            raise ValueError(f"Negative stock or sales value on CSV row {row_number}.")
        if (
            not math.isfinite(row["daily_sales"])
            or not math.isfinite(row["unit_price"])
            or row["unit_price"] < 0
        ):
            raise ValueError(f"Invalid sales or price value on CSV row {row_number}.")

    return rows


@tool
def low_stock(threshold: int) -> str:
    """List products whose quantity is at or below the supplied stock threshold."""
    if threshold < 0:
        raise ValueError("Threshold must be zero or greater.")

    products = [row for row in _read_inventory() if row["quantity"] <= threshold]
    if not products:
        return f"No products have {threshold} or fewer units in stock."

    summary = ", ".join(
        f"{row['item']} ({row['quantity']} units)" for row in products[:10]
    )
    extra = f" and {len(products) - 10} more" if len(products) > 10 else ""
    return f"{len(products)} low-stock product(s): {summary}{extra}."


@tool
def days_of_stock(item: str) -> str:
    """Estimate the number of days a named product will last at its recorded daily sales rate."""
    if not item.strip():
        raise ValueError("Product name cannot be empty.")

    product = next(
        (row for row in _read_inventory() if row["item"].casefold() == item.strip().casefold()),
        None,
    )
    if product is None:
        return f"No inventory record found for '{item.strip()}'."
    if product["daily_sales"] == 0:
        return f"{product['item']}: 0 daily sales recorded; days of stock cannot be estimated."

    days = product["quantity"] / product["daily_sales"]
    return f"{product['item']}: about {days:.1f} days of stock at {product['daily_sales']:g} units/day."


@tool
def draft_reorder_note(item: str, quantity: int) -> str:
    """Draft a reorder recommendation for a product without sending it or placing an order."""
    if not item.strip():
        raise ValueError("Product name cannot be empty.")
    if quantity <= 0:
        raise ValueError("Reorder quantity must be greater than zero.")

    product = next(
        (row for row in _read_inventory() if row["item"].casefold() == item.strip().casefold()),
        None,
    )
    if product is None:
        return f"No inventory record found for '{item.strip()}'; no reorder note was drafted."

    return (
        f"Draft only - not sent: Please restock {quantity} units of {product['item']} "
        f"from {product['supplier']}. Current stock: {product['quantity']} units; "
        f"reorder level: {product['reorder_level']}."
    )


TOOLS = [low_stock, days_of_stock, draft_reorder_note]
