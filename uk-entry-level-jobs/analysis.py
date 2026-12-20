"""Compare payroll jobs, people and hiring rates without pooling their denominators."""

import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
YEARS = (2022, 2023, 2024, 2025)


def read(name):
    with (HERE / "data" / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    series = defaultdict(dict)
    for row in read("payroll.csv"):
        key = ("December payroll jobs", row["industry"], row["age"])
        count = (
            int(row["age_total"])
            if row["table"] == "2"
            else int(row["female"]) + int(row["male"])
        )
        series[key][int(row["december"])] = count

    survey = read("it-professionals.csv")
    for row in survey:
        for age in ("16-24", "25-34", "35-49", "50+", "All ages"):
            key = ("Annual survey of people", "IT professionals", age)
            series[key][int(row["year"])] = int(row[age])

    with (HERE / "results.csv").open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            [
                "measure",
                "group",
                "age",
                *YEARS,
                "change_2023_vs_2022",
                "change_2024_vs_2022",
                "change_2025_vs_2022",
                "pct_change_2025_vs_2022",
            ]
        )
        for key, counts in series.items():
            levels = [counts[y] for y in YEARS]
            changes = [n - levels[0] for n in levels[1:]]
            pct = 100 * changes[-1] / levels[0]
            out.writerow([*key, *levels, *changes, round(pct, 2)])
            print(f"{key[1]} ({key[2]}): {changes[-1]:+,} ({pct:+.2f}%)")

    for row in survey:
        share = int(row["16-24"]) / int(row["All ages"])
        print(
            f"{row['year']}: {share:.1%} of IT professionals were under 25 (1 in {1 / share:.0f})"
        )

    # The DSIT chart already reports percentage changes, not the underlying rates.
    print("UK hiring rates, three months to April 2026 vs one year earlier")
    for row in read("hiring.csv"):
        entry = float(row["entry_change_pct"])
        text = f"{row['name']}: entry {entry:+g}%"
        if row["senior_change_pct"]:
            senior = float(row["senior_change_pct"])
            text += f", senior {senior:+g}%, entry minus senior {entry - senior:+g} pp"
        print(text)


if __name__ == "__main__":
    main()
