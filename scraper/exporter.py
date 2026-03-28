"""Exporter — saves leads to CSV, Excel, or JSON."""

import json
import os
from datetime import datetime

import pandas as pd

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")


def _ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def _generate_filename(prefix: str, ext: str) -> str:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(OUTPUT_DIR, f"{prefix}_{timestamp}.{ext}")


def export_csv(leads: list[dict], prefix: str = "leads") -> str:
    """Export leads to a CSV file. Returns the file path."""
    _ensure_output_dir()
    filepath = _generate_filename(prefix, "csv")
    df = pd.DataFrame(leads)
    df.to_csv(filepath, index=False, encoding="utf-8-sig")
    print(f"Exported {len(leads)} leads to {filepath}")
    return filepath


def export_excel(leads: list[dict], prefix: str = "leads") -> str:
    """Export leads to an Excel file. Returns the file path."""
    _ensure_output_dir()
    filepath = _generate_filename(prefix, "xlsx")
    df = pd.DataFrame(leads)
    df.to_excel(filepath, index=False, engine="openpyxl")
    print(f"Exported {len(leads)} leads to {filepath}")
    return filepath


def export_json(leads: list[dict], prefix: str = "leads") -> str:
    """Export leads to a JSON file. Returns the file path."""
    _ensure_output_dir()
    filepath = _generate_filename(prefix, "json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(leads, f, ensure_ascii=False, indent=2)
    print(f"Exported {len(leads)} leads to {filepath}")
    return filepath
