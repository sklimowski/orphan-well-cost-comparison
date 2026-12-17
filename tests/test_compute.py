from decimal import Decimal
from pathlib import Path

import pytest

from owcc.compute import (
    REQUIRED_COLUMNS,
    build_output,
    compute_measures,
    load_rows,
    main,
    parse_amount,
)

FIXTURE = Path(__file__).parent / "fixtures" / "sample.csv"
DATA = Path(__file__).parents[1] / "data" / "state_figures.csv"


def blank_row(**overrides: str) -> dict[str, str]:
    row = {c: "" for c in REQUIRED_COLUMNS}
    row.update(status="verified", source_title="t", source_url="u", as_of_date="2026-01-01")
    row.update(overrides)
    return row


def test_parse_amount_handles_formatting():
    assert parse_amount("$1,234.50") == Decimal("1234.50")
    assert parse_amount("  ") is None


@pytest.mark.parametrize("bad", ["abc", "-5"])
def test_parse_amount_rejects_bad_values(bad):
    with pytest.raises(ValueError):
        parse_amount(bad)


def test_measures_from_complete_row():
    m = compute_measures(
        blank_row(
            plug_only_spend_usd="1000000",
            closure_spend_usd="1500000",
            overhead_spend_usd="250000",
            total_program_spend_usd="2000000",
            wells_plugged="100",
            sites_closed="50",
        )
    )
    assert m.headline_cost_per_well is None
    assert m.plug_only_cost_per_well == Decimal("10000")
    assert m.closure_cost_per_site == Decimal("30000")
    assert m.overhead_share == Decimal("0.125")


def test_missing_components_give_empty_measures_not_zero():
    m = compute_measures(blank_row(plug_only_spend_usd="500", wells_plugged=""))
    assert m.plug_only_cost_per_well is None
    assert m.closure_cost_per_site is None
    assert m.overhead_share is None


def test_zero_denominator_gives_empty_measure():
    m = compute_measures(blank_row(plug_only_spend_usd="900000", wells_plugged="0"))
    assert m.plug_only_cost_per_well is None


def test_fixture_end_to_end():
    out = build_output(load_rows(FIXTURE))
    by_state = {r["state"]: r for r in out}
    assert by_state["AA"]["headline_cost_per_well_usd"] == "20000"
    assert by_state["AA"]["derived_vs_stated_gap"] == "0.0526"
    assert by_state["AA"]["plug_only_cost_per_well_usd"] == "10000"
    assert by_state["AA"]["closure_cost_per_site_usd"] == "30000"
    assert by_state["AA"]["overhead_share"] == "0.1250"
    assert by_state["BB"]["plug_only_cost_per_well_usd"] == ""
    assert by_state["CC"]["status"] == "inferred"


def test_sourced_rows_require_source(tmp_path):
    p = tmp_path / "x.csv"
    header = ",".join(REQUIRED_COLUMNS)
    vals = ["" for _ in REQUIRED_COLUMNS]
    vals[REQUIRED_COLUMNS.index("status")] = "verified"
    p.write_text(header + "\n" + ",".join(vals) + "\n")
    with pytest.raises(ValueError, match="source_title"):
        load_rows(p)


def test_bad_status_rejected(tmp_path):
    p = tmp_path / "x.csv"
    vals = ["" for _ in REQUIRED_COLUMNS]
    vals[REQUIRED_COLUMNS.index("status")] = "probably"
    p.write_text(",".join(REQUIRED_COLUMNS) + "\n" + ",".join(vals) + "\n")
    with pytest.raises(ValueError, match="status"):
        load_rows(p)


def test_overhead_above_total_rejected(tmp_path):
    p = tmp_path / "x.csv"
    row = blank_row(overhead_spend_usd="10", total_program_spend_usd="5")
    p.write_text(",".join(REQUIRED_COLUMNS) + "\n" + ",".join(row[c] for c in REQUIRED_COLUMNS) + "\n")
    with pytest.raises(ValueError, match="overhead"):
        load_rows(p)


def test_missing_column_rejected(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("state\nCO\n")
    with pytest.raises(ValueError, match="missing columns"):
        load_rows(p)


def test_repository_data_file_loads():
    load_rows(DATA)


# Expected values below are the per-well figures recorded in the Article 20
# verification notes (2026-12-17), with CO FY2026 spend
# taken from the ECMC FY2026 report, p. 5.  If the data file changes, these should
# only change when the notes do.
EXPECTED = {
    ("CO", "2026-06-30"): {"headline_cost_per_well_usd": "164749", "derived_vs_stated_gap": "0.0000"},
    ("CO", "2025-06-30"): {"headline_cost_per_well_usd": "161368"},
    ("TX", "2026-08-31"): {"plug_only_cost_per_well_usd": "62138"},
    ("NM", "2026-06-30"): {"headline_cost_per_well_usd": "249123", "derived_vs_stated_gap": "0.0556"},
    ("KS", "2024-11"): {"plug_only_cost_per_well_usd": "10134"},
    ("ND", "2025"): {
        "plug_only_cost_per_well_usd": "62245",
        "closure_cost_per_site_usd": "187056",
        "headline_cost_per_well_usd": "356923",
        "overhead_share": "0.0096",
    },
}


def test_repository_figures_match_verification_notes():
    out = {(r["state"], r["period_end"]): r for r in build_output(load_rows(DATA))}
    for key, expected in EXPECTED.items():
        for col, value in expected.items():
            assert out[key][col] == value, (key, col)


def test_louisiana_flagged_no_data():
    out = [r for r in build_output(load_rows(DATA)) if r["state"] == "LA"]
    assert out and all(r["status"] == "no_data" for r in out)
    assert all(r["headline_cost_per_well_usd"] == "" for r in out)


def test_cli_writes_file(tmp_path):
    dest = tmp_path / "out.csv"
    assert main([str(FIXTURE), "-o", str(dest)]) == 0
    assert dest.read_text().startswith("state,program")
