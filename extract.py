# /// script
# requires-python = ">=3.10"
# dependencies = ["openpyxl==3.1.5"]
# ///
"""Optional: rebuild the CSV inputs from the 12 source files in sources.csv."""

import csv
import hashlib
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".sources"
JOBS = ROOT / "uk-entry-level-jobs" / "data"
FIRMS = ROOT / "uk-small-businesses" / "data"


def sources():
    """Cache exact source editions locally. Do not silently mix in revised figures."""
    CACHE.mkdir(exist_ok=True)
    with (ROOT / "sources.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            path = CACHE / row["file"]
            if not path.exists():
                print("Downloading", path.name, flush=True)
                command = [
                    "curl",
                    "-fsSL",
                    "--max-time",
                    "60",
                    "--retry",
                    "2",
                    "--retry-delay",
                    "10",
                    row["url"],
                ]
                content = subprocess.check_output(command)
                time.sleep(3)  # Space requests to the statistics service.
            else:
                content = path.read_bytes()
            if hashlib.sha256(content).hexdigest() != row["sha256"]:
                raise SystemExit(
                    f"Unexpected edition of {path.name}. Check the source before rebuilding."
                )
            if not path.exists():
                path.write_bytes(content)


def write(path, header, rows):
    rows = list(rows)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    print(path.name, len(rows), "rows")


def enterprises():
    for year in range(2019, 2027):
        suffix = "new" if year == 2025 else ""
        path = CACHE / f"ukbusinessworkbook{year}{suffix}.xlsx"
        book = load_workbook(path, read_only=True, data_only=True)
        # Table 4 labels include the SIC code and industry name in one cell.
        for label, *counts in book["Table 4"].iter_rows(max_col=8, values_only=True):
            match = re.fullmatch(r"(\d{4})\s*:\s*(.+)", str(label))
            if match:
                yield year, *match.groups(), *counts
        book.close()


def payroll():
    industries = {
        "2": "All industries (age only)",
        "3": "All industries (age and sex)",
        "12": "Accommodation and food services",
        "13": "Information and communication",
    }
    with ZipFile(CACHE / "pay.ods") as book:
        root = ET.fromstring(book.read("content.xml"))
    table = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
    value = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}value"
    for sheet in root.iter(table + "table"):
        number = sheet.get(table + "name")
        if number not in industries:
            continue
        rows = sheet.findall(table + "table-row")
        names = ["".join(c.itertext()) for c in rows[2]]
        for row in rows[3:]:
            date = "".join(row[0].itertext())
            if not re.fullmatch("December 202[2-5]", date):
                continue
            for age in ("18 to 24", "35 to 49"):
                key = (number, date[-4:], industries[number], age)
                if number == "2":
                    yield (*key, int(row[names.index("Total:" + age)].get(value)), None, None)
                else:
                    cols = [names.index(f"Total:{sex}:{age}") for sex in ("Female", "Male")]
                    yield (*key, None, *(int(row[i].get(value)) for i in cols))


def occupations():
    book = load_workbook(CACHE / "aps.xlsx", read_only=True, data_only=True)
    for year in range(2022, 2026):
        sheet = book[f"JD{year % 100}"]
        row = next(r for r in sheet.values if r[1] == "213 Information Technology Professionals")
        # Keep the published total rather than summing rounded estimates.
        yield year, *row[2:7]
    book.close()


def hiring():
    # The SVGs store the original chart labels as comments next to the paths.
    def labels(name):
        return re.findall(r"<!-- (.*?) -->", (CACHE / name).read_text(encoding="utf-8"))

    roles = labels("roles.svg")
    percentages = [float(s[:-1]) for s in roles if re.fullmatch(r"[+-]\d+\.\d+%", s)]
    for role in ("Software Engineer", "Retail Assistant"):
        yield "Occupation", role, percentages[roles.index(role)], None
    fields = labels("hiring.svg")
    for field in ("Engineering", "Finance", "Legal", "Sales"):
        # Labels run entry → manager → senior. Legal shows only the two endpoints.
        end = fields.index(field)
        start = end - (2 if field == "Legal" else 3)
        yield "Function", field, int(fields[start][:-1]), int(fields[end - 1][:-1])


if __name__ == "__main__":
    sources()
    write(
        FIRMS / "enterprises.csv",
        ["march", "sic", "industry", "0-4", "5-9", "10-19", "20-49", "50-99", "100-249", "250+"],
        enterprises(),
    )
    write(
        JOBS / "payroll.csv",
        ["table", "december", "industry", "age", "age_total", "female", "male"],
        payroll(),
    )
    write(
        JOBS / "it-professionals.csv",
        ["year", "16-24", "25-34", "35-49", "50+", "All ages"],
        occupations(),
    )
    write(
        JOBS / "hiring.csv", ["level", "name", "entry_change_pct", "senior_change_pct"], hiring()
    )
