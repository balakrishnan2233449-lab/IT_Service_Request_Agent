"""Day 2: read the CSV, XLSX and PDF files. These functions only READ."""
import csv
from pathlib import Path

import openpyxl
from pypdf import PdfReader

BASE = Path(__file__).resolve().parent.parent
KNOWLEDGE = BASE / "KnowledgeSource"


class DataError(Exception):
    """A project file is missing, unreadable or has bad values."""


def read_csv(path):
    """Return the rows as dictionaries. Lines starting with # are labels and are skipped."""
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(line for line in f if not line.startswith("#")))
    except (OSError, UnicodeError) as error:
        raise DataError(f"Cannot read {Path(path).name}: {error}")


def read_xlsx(name):
    """Row 1 is the synthetic-data label, row 2 is the header."""
    try:
        sheet = openpyxl.load_workbook(KNOWLEDGE / name, data_only=True).active
    except Exception as error:
        raise DataError(f"Cannot read {name}: {error}")
    rows = list(sheet.iter_rows(min_row=2, values_only=True))
    records = []
    for number, row in enumerate(rows[1:], start=3):
        if any(value is not None for value in row):
            record = dict(zip(rows[0], row))
            record["_source"] = f"{name}, sheet {sheet.title}, row {number}"
            records.append(record)
    return records


def read_pdf_pages(name="it_policies.pdf"):
    try:
        return [page.extract_text() for page in PdfReader(KNOWLEDGE / name).pages]
    except Exception as error:
        raise DataError(f"Cannot read {name}: {error}")
