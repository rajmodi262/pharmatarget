"""The analyst deliverables: the SQL pack runner and the Excel business case."""
from __future__ import annotations

import duckdb
import pandas as pd
import yaml
from openpyxl import load_workbook

from src.config import ROOT
from src.report import excel_model, sql_answers


def test_every_query_states_its_question_and_skills():
    files = sorted(sql_answers.SQL_DIR.glob("*.sql"))
    assert len(files) >= 10
    for f in files:
        q, skills, finding = sql_answers.header(f.read_text(encoding="utf-8"))
        assert "?" in q, f.name
        assert skills and finding, f.name


def test_every_query_parses_against_the_mart_schemas():
    con = duckdb.connect()
    con.execute("""CREATE TABLE hcp (npi BIGINT, year INT, specialty_group VARCHAR, region VARCHAR,
        state VARCHAR, class_fills DOUBLE, brand_fills DOUBLE, class_fills_observed DOUBLE,
        class_fills_prior DOUBLE, brand_share_delta DOUBLE, all_drug_clms DOUBLE,
        suppressed_clms DOUBLE)""")
    con.execute("""CREATE TABLE scored (npi BIGINT, state VARCHAR, in_market BOOLEAN,
        opportunity DOUBLE, brand_fills DOUBLE, class_fills DOUBLE, volume_decile INT,
        opportunity_decile INT, decile_shift INT)""")
    con.execute("CREATE TABLE pay (npi BIGINT, year INT, pay_food_count_focus DOUBLE)")
    for f in sorted(sql_answers.SQL_DIR.glob("*.sql")):
        try:
            con.execute(f.read_text(encoding="utf-8")).df()
        except duckdb.Error as e:
            raise AssertionError(f"{f.name}: {e}") from e


def test_markdown_table_formats_large_integers():
    md = sql_answers.to_markdown(pd.DataFrame({"a": [12345, 3], "b": ["x", None],
                                               "c": [16357926.0, 2.5]}))
    assert md.splitlines()[0] == "| a | b | c |"
    assert "12,345" in md and "16,357,926" in md and "2.5" in md


def _manifest() -> dict:
    payoff = [{"decision": d, "n_reps": n, "response_x": x, "value_vs_hold": v}
              for x, row in {0.5: (3.0, 0.0, -9.0, 2.0), 2.0: (-9.0, 0.0, 6.0, 1.0)}.items()
              for d, n, v in zip(("cut", "hold", "grow", "pilot"), (40, 60, 90, 60), row, strict=True)]
    belief = [{"median_x": x, "act_now": a, "pilot_then_decide": p, "pilot_cost": 1.0, "evpi": 2.0}
              for x, a, p in ((0.5, 1.0, 3.0), (2.0, 9.0, 4.0))]
    return {"business_case_value": {"payoff": payoff, "by_belief": belief, "grow_pays_above_x": 1.48,
                                    "pilot_best_band_x": [0.4, 1.0]},
            "retargeting_value": {"calls_per_target_per_year": 12.99,
                                  "hybrid_vs_volume_contribution": 4_172_658.0},
            "pilot_design": {"required_ceiling": 0.01716}}


def test_workbook_has_live_formulas_and_model_values(tmp_path):
    econ = yaml.safe_load((ROOT / "config" / "economics.yaml").read_text(encoding="utf-8"))
    wb = excel_model.build(_manifest(), econ)
    out = tmp_path / "bc.xlsx"
    wb.save(out)
    wb = load_workbook(out)
    assert wb.sheetnames == ["Read me", "Inputs", "Force economics", "Sensitivity",
                             "Headcount decision", "Value of the pilot"]
    fe = wb["Force economics"]
    assert fe["B11"].value == "=B10*B6"
    assert wb["Inputs"]["F5"].value.startswith("=INDEX(")
    hd = wb["Headcount decision"]
    assert hd["B5"].value == 3.0 and hd["E6"].value == 1.0
    assert any(str(c.value).startswith("=INDEX($B$") for row in hd.iter_rows() for c in row)
