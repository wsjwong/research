"""Compare UK enterprises by employment size. Standard library only."""

import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOFTWARE = ("6201", "5821", "5829")  # Programming, game publishers, software publishers
CONSULTING = ("6202", "7022")


def main():
    small = defaultdict(dict)
    larger = defaultdict(dict)
    names = {}
    with (HERE / "data/enterprises.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            year = int(row["march"])
            code = row["sic"]  # Preserve leading zeros.
            names[code] = row["industry"]
            small[year][code] = int(row["0-4"])
            larger[year][code] = sum(
                int(row[k]) for k in ("5-9", "10-19", "20-49", "50-99", "100-249", "250+")
            )

    # Rank by net change, not percentage change. No growth rate from a zero base.
    changes = {code: small[2026][code] - small[2021][code] for code in names}
    order = sorted(names, key=lambda code: (changes[code], code))
    with (HERE / "results.csv").open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            [
                "sic",
                "industry",
                "small_2021",
                "small_2026",
                "small_change",
                "small_change_pct",
                "larger_2021",
                "larger_2026",
                "larger_change",
            ]
        )
        for code in order:
            base, end = small[2021][code], small[2026][code]
            first, last = larger[2021][code], larger[2026][code]
            pct = round(100 * (end - base) / base, 2) if base else None
            out.writerow(
                [code, names[code], base, end, end - base, pct, first, last, last - first]
            )

    software = {y: sum(row[c] for c in SOFTWARE) for y, row in small.items()}
    consulting = {y: sum(row[c] for c in CONSULTING) for y, row in small.items()}
    with (HERE / "trends.csv").open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            [
                "march",
                "hair_and_beauty",
                "consulting",
                "programming",
                "game_publishers",
                "other_software_publishers",
                "software",
                "software_yoy_change",
            ]
        )
        for year in sorted(small):
            row = small[year]
            change = software[year] - software[year - 1] if year - 1 in software else None
            out.writerow(
                [
                    year,
                    row["9602"],
                    consulting[year],
                    *(row[c] for c in SOFTWARE),
                    software[year],
                    change,
                ]
            )

    print(f"March 2021 to March 2026 • {len(order)} industries • 0–4 people")
    for code in order[:2]:
        print(f"{names[code]}: {changes[code]:+,}")
    fall = consulting[2021] - consulting[2026]
    early = consulting[2021] - consulting[2022]
    print(f"Consulting: {early:,} of the {fall:,} decline ({early / fall:.1%}) in year one")
    for start in (2021, 2023, 2025):
        hair_change = small[2026]["9602"] - small[start]["9602"]
        print(
            f"{start}–26: hair & beauty {hair_change:+,}, software {software[2026] - software[start]:+,}"
        )


if __name__ == "__main__":
    main()
