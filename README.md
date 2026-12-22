# PharmaTarget

A sales team of 60 can visit only some doctors. Most teams visit the ones who already prescribe a lot. PharmaTarget finds a better list.

![Sales areas before and after the change](outputs/figures/E5_territory_before_after.png)

## The answer

Keep the same 60 people. Change whom they visit. In a year the model had never seen:

- The new list caught **1.19 times** the market-share growth of the usual list (range 1.16 to 1.21).
- It kept **91%** of the total growth (range 89% to 92%).

The data is real and public: 80 million rows about medicines paid by US Medicare.

## Where to start

| If you work in | Open |
|---|---|
| Consulting | [Slides](outputs/PharmaTarget_Executive.pdf) or [one page](outputs/PharmaTarget_OnePager.pdf) |
| Data science | [How it was tested](docs/FULL_REPORT.md#the-data-science) |
| Engineering | [How to run it](docs/FULL_REPORT.md#run-it) |

![How much more growth the new list caught](outputs/figures/E2_backtest_lift.png)

## How it works

```mermaid
flowchart LR
  P["Medicare prescriptions<br/>by doctor and drug"] --> S["SQL tables, one row<br/>per doctor and year"]
  O["Payments from<br/>drug companies"] --> S
  G["Areas and population"] --> S
  S --> C["58 data checks"] --> M["Model: how much more<br/>could this doctor grow?"]
  M --> L["Visit list for 60 people"] --> T["Fair sales areas"]
  M --> B["Test on a year<br/>the model never saw"]
  L & T & B --> W["Slides, reports<br/>and web app"]
```

## Run it

```bash
git clone https://github.com/rajmodi262/pharmatarget.git
cd pharmatarget
pip install -r requirements.lock
python -m src.pipeline --synthetic --sample
python -m uvicorn api.main:app
```

This takes about three minutes and uses a small made-up sample. Open http://localhost:8000. The project has 240 Python tests and 73 for the web page.

## Limits

- It shows where growth happened. It cannot prove that a visit caused it. A pilot would be needed.
- Only Medicare patients are in the data, so younger people are missing.
- The data is about 17 months old when published.

Everything else is in the [full report](docs/FULL_REPORT.md): method, findings, all ten limits and what an audit changed.
