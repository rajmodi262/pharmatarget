"""The business case as a live Excel model a finance reviewer can audit.

    python -m src.report.excel_model

Writes outputs/PharmaTarget_BusinessCase.xlsx. The Python models compute the
hard parts (the back-test, the response curve, the payoff grid); this workbook
lays them out with live formulas so a reviewer can change an assumption and
watch the answer move, without running Python.

Colour code, the banking convention:
    blue text     an input you may change
    black text    a formula
    green text    a value carried in from the Python model (data/manifest.json)
"""
from __future__ import annotations

import json

import yaml
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

from src.config import ROOT
from src.utils.io import get_logger

log = get_logger(__name__)

OUT = ROOT / "outputs" / "PharmaTarget_BusinessCase.xlsx"
PLUM, TERRA, PAPER = "3A1F34", "C75A3A", "F8EEEA"
INPUT, LINKED = Font(color="1F4FB4"), Font(color="2E7D32")
BOLD, HEAD = Font(bold=True), Font(bold=True, color="FFFFFF")
HEAD_FILL, NOTE = PatternFill("solid", fgColor=PLUM), Font(italic=True, color="785C6C")
TITLE = Font(bold=True, size=14, color=PLUM)
THIN = Border(bottom=Side(style="thin", color="E2CDC8"))
USD, USDM, PCT, NUM = '"$"#,##0', '"$"#,##0.0,,"M"', "0.0%", "#,##0"


def _title(ws, text: str, sub: str) -> None:
    ws["A1"], ws["A2"] = text, sub
    ws["A1"].font, ws["A2"].font = TITLE, NOTE


def _header(ws, row: int, labels: list[str]) -> None:
    for i, label in enumerate(labels, 1):
        c = ws.cell(row=row, column=i, value=label)
        c.font, c.fill = HEAD, HEAD_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _widths(ws, widths: list[int]) -> None:
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w


def build(manifest: dict, econ: dict) -> Workbook:
    bc, rt, pilot = manifest["business_case_value"], manifest["retargeting_value"], manifest["pilot_design"]
    wb = Workbook()

    # ---------------------------------------------------------------- cover
    ws = wb.active
    ws.title = "Read me"
    _title(ws, "PharmaTarget: business case model",
           "Northwind Pharma DOAC field force. Generated from data/manifest.json by src/report/excel_model.py")
    rows = [
        ("Question", "Should the brand grow, hold or cut its 60-rep field force, and what is re-targeting worth?"),
        ("Answer", "Hold 60 reps, re-target on the 50/50 blend, and run a 20% hold-out pilot. The pilot has the "
                   "lowest worst-case regret of any decision (sheet 4)."),
        ("How to use", "Change blue cells on 'Inputs'. Pick a scenario and a belief about call response from the "
                       "dropdowns. Every black cell recalculates."),
        ("Blue", "Input you may change"),
        ("Black", "Formula"),
        ("Green", "Value carried in from the Python model; change it by re-running the pipeline"),
        ("Sheets", "1 Inputs · 2 Force economics · 3 Sensitivity · 4 Headcount decision · 5 Value of the pilot"),
        ("Caveat", "Call response is NOT identified from public data. Every dollar here is conditional on a "
                   "response assumption, which is why the recommendation is to measure it."),
    ]
    for i, (k, v) in enumerate(rows, 4):
        ws.cell(row=i, column=1, value=k).font = BOLD
        ws.cell(row=i, column=2, value=v).alignment = Alignment(wrap_text=True, vertical="top")
    ws["A7"].font, ws["A8"].font = Font(bold=True, color="1F4FB4"), BOLD
    ws["A9"].font = Font(bold=True, color="2E7D32")
    _widths(ws, [14, 100])

    # ---------------------------------------------------------------- inputs
    ws = wb.create_sheet("Inputs")
    _title(ws, "1  Inputs", "Low / base / high from config/economics.yaml; the active column is chosen by the scenario")
    _header(ws, 4, ["Assumption", "Unit", "Low", "Base", "High", "Active", "Basis"])
    spec = [
        ("Net revenue per 30-day fill", "USD", econ["net_revenue_per_30day_fill"], USD),
        ("Contribution margin", "fraction", econ["contribution_margin"], PCT),
        ("Rep cost, fully loaded", "USD/yr", econ["rep_cost_annual"], USD),
        ("Calls per rep per day", "calls", econ["calls_per_rep_per_day"], NUM),
        ("Selling days per month", "days", econ["selling_days_per_month"], NUM),
    ]
    for r, (label, unit, d, fmt) in enumerate(spec, 5):
        ws.cell(row=r, column=1, value=label)
        ws.cell(row=r, column=2, value=unit)
        for col, key in ((3, "low"), (4, "base"), (5, "high")):
            c = ws.cell(row=r, column=col, value=d[key])
            c.font, c.number_format = INPUT, fmt
        c = ws.cell(row=r, column=6, value=f'=INDEX(C{r}:E{r},MATCH($B$13,{{"Low","Base","High"}},0))')
        c.number_format, c.font = fmt, BOLD
        ws.cell(row=r, column=7, value=" ".join(str(d.get("basis", "")).split())[:240]).alignment = \
            Alignment(wrap_text=True, vertical="top")
    ws["A11"], ws["B11"] = "Reps today", 60
    ws["B11"].font = INPUT
    ws["A13"], ws["B13"] = "Scenario", "Base"
    ws["A13"].font, ws["B13"].font = BOLD, Font(bold=True, color="1F4FB4")
    dv = DataValidation(type="list", formula1='"Low,Base,High"', allow_blank=False)
    ws.add_data_validation(dv)
    dv.add("B13")
    ws["C13"] = "<- pick Low, Base or High; column F follows"
    ws["C13"].font = NOTE
    model = [
        ("Calls per target per year (call plan)", rt["calls_per_target_per_year"], "#,##0.00"),
        ("Break-even response (share of remaining opportunity per year)", pilot["required_ceiling"], "0.00%"),
        ("Extra branded fills/yr from re-targeting, at break-even response",
         round(rt["hybrid_vs_volume_contribution"] / (econ["net_revenue_per_30day_fill"]["base"]
                                                       * econ["contribution_margin"]["base"])), NUM),
        ("Response at which growing the force pays (x break-even)", bc["grow_pays_above_x"], "0.00"),
    ]
    ws["A15"] = "From the Python model"
    ws["A15"].font = BOLD
    for r, (label, v, fmt) in enumerate(model, 16):
        ws.cell(row=r, column=1, value=label)
        c = ws.cell(row=r, column=6, value=v)
        c.font, c.number_format = LINKED, fmt
    _widths(ws, [58, 10, 12, 12, 12, 14, 90])

    # ---------------------------------------------------------------- force economics
    ws = wb.create_sheet("Force economics")
    _title(ws, "2  Force economics and the value of re-targeting", "All formulas; inputs live on sheet 1")
    ws["A4"], ws["B4"] = "Response, as a multiple of break-even", 1.0
    ws["B4"].font = Font(bold=True, color="1F4FB4")
    dv = DataValidation(type="list", formula1='"0.25,0.5,1,2,4"', allow_blank=False)
    ws.add_data_validation(dv)
    dv.add("B4")
    ws["C4"] = "<- unknown from public data: this is what the pilot measures"
    ws["C4"].font = NOTE
    calc = [
        ("Contribution per fill", "=Inputs!F5*Inputs!F6", USD),
        ("Annual call capacity", "=Inputs!B11*Inputs!F8*Inputs!F9*12", NUM),
        ("Prescribers the force can serve", "=B7/Inputs!F16", NUM),
        ("Field force cost per year", "=Inputs!B11*Inputs!F7", USD),
        ("Extra fills/yr from re-targeting at this response", "=Inputs!F18*B4", NUM),
        ("Value of re-targeting per year", "=B10*B6", USD),
        ("...as a share of field cost", "=B11/B9", PCT),
        ("Cost of re-targeting", 0, USD),
    ]
    for r, (label, f, fmt) in enumerate(calc, 6):
        ws.cell(row=r, column=1, value=label)
        c = ws.cell(row=r, column=2, value=f)
        c.number_format = fmt
        c.border = THIN
    ws["B13"].font = INPUT
    ws["A15"] = ("Re-targeting moves the same reps and the same calls to different prescribers, so it costs "
                 "nothing and its value is positive at any response above zero. The headcount question "
                 "(sheet 4) is where the response assumption bites.")
    ws["A15"].alignment = Alignment(wrap_text=True)
    ws.merge_cells("A15:C17")
    _widths(ws, [52, 18, 60])

    # ---------------------------------------------------------------- sensitivity
    ws = wb.create_sheet("Sensitivity")
    _title(ws, "3  Value of re-targeting per year: response x net price",
           "Each cell = extra fills at break-even x response multiple x price x margin")
    multiples = [0.25, 0.5, 1, 2, 4]
    prices = [231, 300, 346, 380, 450, 594.10]
    ws["A4"] = "Response (x break-even)  \\  Net price per fill"
    ws["A4"].font = BOLD
    for j, p in enumerate(prices, 2):
        c = ws.cell(row=4, column=j, value=p)
        c.font, c.number_format = Font(bold=True, color="1F4FB4"), USD
    for i, mlt in enumerate(multiples, 5):
        c = ws.cell(row=i, column=1, value=mlt)
        c.font, c.number_format = Font(bold=True, color="1F4FB4"), '0.00"x"'
        for j in range(2, 2 + len(prices)):
            col = chr(64 + j)
            c = ws.cell(row=i, column=j, value=f"=Inputs!$F$18*$A{i}*{col}$4*Inputs!$F$6")
            c.number_format = USDM
    ws["A11"] = ("$231 is the 2026 Medicare negotiated price, $346 the direct-to-consumer cash price, $594.10 "
                 "list. Even at the Medicare price and a quarter of break-even response, re-targeting is free "
                 "and positive.")
    ws["A11"].alignment = Alignment(wrap_text=True)
    ws.merge_cells("A11:G13")
    _widths(ws, [44, 13, 13, 13, 13, 13, 13])

    # ---------------------------------------------------------------- headcount decision
    ws = wb.create_sheet("Headcount decision")
    _title(ws, "4  Headcount decision under uncertainty: minimax regret",
           "Two-year value vs holding 60 reps, by true call response (green: from src/models/value.py)")
    decisions = ["cut", "hold", "grow", "pilot"]
    labels = {"cut": "Cut to 40", "hold": "Hold 60", "grow": "Grow to 90", "pilot": "Hold 60 + 20% pilot"}
    grid: dict[float, dict[str, float]] = {}
    for r in bc["payoff"]:
        grid.setdefault(r["response_x"], {})[r["decision"]] = r["value_vs_hold"]
    xs = sorted(grid)
    _header(ws, 4, ["True response (x break-even)"] + [labels[d] for d in decisions] + ["Best"])
    for i, x in enumerate(xs, 5):
        ws.cell(row=i, column=1, value=x).number_format = '0.00"x"'
        for j, d in enumerate(decisions, 2):
            c = ws.cell(row=i, column=j, value=grid[x][d])
            c.font, c.number_format = LINKED, USDM
        ws.cell(row=i, column=6, value=f"=INDEX($B$4:$E$4,MATCH(MAX(B{i}:E{i}),B{i}:E{i},0))")
    last = 4 + len(xs)
    r0 = last + 2
    ws.cell(row=r0, column=1, value="Regret = best value at that response minus this decision's").font = BOLD
    _header(ws, r0 + 1, ["True response (x break-even)"] + [labels[d] for d in decisions])
    for k, x in enumerate(xs):
        i, src = r0 + 2 + k, 5 + k
        ws.cell(row=i, column=1, value=x).number_format = '0.00"x"'
        for j in range(2, 6):
            col = chr(64 + j)
            ws.cell(row=i, column=j, value=f"=MAX($B{src}:$E{src})-{col}{src}").number_format = USDM
    worst = r0 + 2 + len(xs)
    ws.cell(row=worst, column=1, value="Worst-case regret").font = BOLD
    for j in range(2, 6):
        col = chr(64 + j)
        c = ws.cell(row=worst, column=j, value=f"=MAX({col}{r0 + 2}:{col}{worst - 1})")
        c.number_format, c.font = USDM, BOLD
    ws.cell(row=worst + 2, column=1, value="Minimax-regret decision").font = BOLD
    c = ws.cell(row=worst + 2, column=2,
                value=f"=INDEX($B${r0 + 1}:$E${r0 + 1},MATCH(MIN(B{worst}:E{worst}),B{worst}:E{worst},0))")
    c.font = Font(bold=True, color=TERRA, size=12)
    ws.cell(row=worst + 3, column=1,
            value="The pilot never wins outright at a known response, but it is never badly wrong: that is "
                  "the case for measuring before deciding.").font = NOTE
    _widths(ws, [30, 16, 16, 16, 20, 20])

    # ---------------------------------------------------------------- value of the pilot
    ws = wb.create_sheet("Value of the pilot")
    _title(ws, "5  What is the pilot worth, given what you believe?",
           "Expected two-year value vs holding blind, for a belief centred on each response (green: model output)")
    _header(ws, 4, ["Belief: median response (x break-even)", "Act now: best of cut/hold/grow",
                    "Pilot, then decide", "Pilot cost", "Value of perfect information", "Best"])
    beliefs = bc["by_belief"]
    for i, b in enumerate(beliefs, 5):
        ws.cell(row=i, column=1, value=b["median_x"]).number_format = '0.00"x"'
        for j, key in ((2, "act_now"), (3, "pilot_then_decide"), (4, "pilot_cost"), (5, "evpi")):
            c = ws.cell(row=i, column=j, value=b[key])
            c.font, c.number_format = LINKED, USDM
        ws.cell(row=i, column=6, value=f'=IF(C{i}>B{i},"Pilot, then decide","Act now")')
    last = 4 + len(beliefs)
    ws.cell(row=last + 2, column=1, value="Your belief (x break-even)").font = BOLD
    ws.cell(row=last + 2, column=2, value=1.0).font = Font(bold=True, color="1F4FB4")
    dv = DataValidation(type="list", formula1=f"=$A$5:$A${last}", allow_blank=False)
    ws.add_data_validation(dv)
    dv.add(f"B{last + 2}")
    ws.cell(row=last + 3, column=1, value="Recommended").font = BOLD
    c = ws.cell(row=last + 3, column=2, value=f"=VLOOKUP(B{last + 2},$A$5:$F${last},6,FALSE)")
    c.font = Font(bold=True, color=TERRA, size=12)
    ws.cell(row=last + 4, column=1, value="Pilot value at that belief").font = BOLD
    c = ws.cell(row=last + 4, column=2, value=f"=VLOOKUP(B{last + 2},$A$5:$F${last},3,FALSE)")
    c.number_format = USDM
    ws.cell(row=last + 6, column=1,
            value=f"The pilot is the best choice for beliefs from {bc['pilot_best_band_x'][0]}x to "
                  f"{bc['pilot_best_band_x'][1]}x break-even. Outside that band you are already sure "
                  "enough to act without it.").font = NOTE
    _widths(ws, [36, 28, 20, 16, 26, 20])

    for s in wb.worksheets:
        s.sheet_view.showGridLines = False
        s.freeze_panes = "A4" if s.title != "Read me" else None
    return wb


def run() -> None:
    manifest = json.loads((ROOT / "data" / "manifest.json").read_text(encoding="utf-8"))
    econ = yaml.safe_load((ROOT / "config" / "economics.yaml").read_text(encoding="utf-8"))
    wb = build(manifest, econ)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    log.info("Wrote %s", OUT.relative_to(ROOT))


if __name__ == "__main__":
    run()
