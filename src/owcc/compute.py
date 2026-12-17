"""Compute comparable cost measures from state-reported orphan well figures.

Each row in the input CSV is one state program over one reporting period,
recorded under that state's own definitions.  The script never fills a
missing figure: if a state doesn't report a component, the measure that
needs it comes back empty and the reason is carried in the output.
"""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

REQUIRED_COLUMNS = (
    "state",
    "program",
    "period_start",
    "period_end",
    "as_of_date",
    "source_date",
    "reported_spend_usd",
    "agency_stated_cost_per_well_usd",
    "plug_only_spend_usd",
    "closure_spend_usd",
    "overhead_spend_usd",
    "total_program_spend_usd",
    "wells_plugged",
    "sites_closed",
    "spend_definition",
    "count_definition",
    "status",
    "source_title",
    "source_url",
    "source_locator",
    "notes",
)

VALID_STATUS = {"verified", "inferred", "no_data"}

OUTPUT_COLUMNS = (
    "state",
    "program",
    "period_start",
    "period_end",
    "as_of_date",
    "status",
    "headline_cost_per_well_usd",
    "agency_stated_cost_per_well_usd",
    "derived_vs_stated_gap",
    "plug_only_cost_per_well_usd",
    "closure_cost_per_site_usd",
    "overhead_share",
    "spend_definition",
    "count_definition",
    "source_title",
    "source_url",
    "source_locator",
    "notes",
)


@dataclass(frozen=True)
class Measures:
    headline_cost_per_well: Decimal | None
    derived_vs_stated_gap: Decimal | None
    plug_only_cost_per_well: Decimal | None
    closure_cost_per_site: Decimal | None
    overhead_share: Decimal | None


def parse_amount(value: str) -> Decimal | None:
    """Parse a dollar amount or count.  Blank means not reported."""
    text = value.strip().replace(",", "").replace("$", "")
    if not text:
        return None
    try:
        amount = Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f"not a number: {value!r}") from exc
    if amount < 0:
        raise ValueError(f"negative value: {value!r}")
    return amount


def safe_ratio(numerator: Decimal | None, denominator: Decimal | None) -> Decimal | None:
    if numerator is None or denominator is None or denominator == 0:
        return None
    return numerator / denominator


def compute_measures(row: dict[str, str]) -> Measures:
    """Compute measures from one row.

    headline_cost_per_well is the agency's reported spend divided by its
    reported well count, under whatever definition that agency uses.  It is
    the figure most often compared across states, and the one that can't be.
    """
    reported = parse_amount(row["reported_spend_usd"])
    stated = parse_amount(row["agency_stated_cost_per_well_usd"])
    plug = parse_amount(row["plug_only_spend_usd"])
    closure = parse_amount(row["closure_spend_usd"])
    overhead = parse_amount(row["overhead_spend_usd"])
    total = parse_amount(row["total_program_spend_usd"])
    wells = parse_amount(row["wells_plugged"])
    sites = parse_amount(row["sites_closed"])
    headline = safe_ratio(reported, wells)
    gap = None if headline is None or not stated else headline / stated - 1
    return Measures(
        headline_cost_per_well=headline,
        derived_vs_stated_gap=gap,
        plug_only_cost_per_well=safe_ratio(plug, wells),
        closure_cost_per_site=safe_ratio(closure, sites),
        overhead_share=safe_ratio(overhead, total),
    )


def validate_row(row: dict[str, str], line: int) -> None:
    status = row["status"].strip()
    if status not in VALID_STATUS:
        raise ValueError(f"line {line}: status must be one of {sorted(VALID_STATUS)}, got {status!r}")
    if status != "no_data":
        for col in ("source_title", "source_url", "as_of_date"):
            if not row[col].strip():
                raise ValueError(f"line {line}: {col} is required when status is {status}")
    overhead = parse_amount(row["overhead_spend_usd"])
    total = parse_amount(row["total_program_spend_usd"])
    if overhead is not None and total is not None and overhead > total:
        raise ValueError(f"line {line}: overhead exceeds total program spend")


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{path}: missing columns {missing}")
        rows = list(reader)
    for i, row in enumerate(rows, start=2):
        validate_row(row, i)
    return rows


def fmt_money(value: Decimal | None) -> str:
    return "" if value is None else str(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def fmt_share(value: Decimal | None) -> str:
    if value is None:
        return ""
    q = value.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
    return str(q.copy_abs() if q == 0 else q)  # avoid printing -0.0000


def build_output(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    out = []
    for row in rows:
        m = compute_measures(row)
        out.append(
            {
                **{c: row[c] for c in OUTPUT_COLUMNS if c in row},
                "headline_cost_per_well_usd": fmt_money(m.headline_cost_per_well),
                "derived_vs_stated_gap": fmt_share(m.derived_vs_stated_gap),
                "plug_only_cost_per_well_usd": fmt_money(m.plug_only_cost_per_well),
                "closure_cost_per_site_usd": fmt_money(m.closure_cost_per_site),
                "overhead_share": fmt_share(m.overhead_share),
            }
        )
    return out


def write_output(rows: list[dict[str, str]], dest) -> None:
    writer = csv.DictWriter(dest, fieldnames=OUTPUT_COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", type=Path, nargs="?", default=Path("data/state_figures.csv"))
    parser.add_argument("-o", "--output", type=Path, help="write CSV here instead of stdout")
    args = parser.parse_args(argv)
    result = build_output(load_rows(args.input))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", newline="", encoding="utf-8") as fh:
            write_output(result, fh)
    else:
        write_output(result, sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
