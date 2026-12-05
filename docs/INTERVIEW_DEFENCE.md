# Interview defence

What a sharp interviewer will ask about PharmaTarget, and the answer in three
sentences or fewer. Numbers are from `data/manifest.json` (real CMS data,
2022–2024). Learn the **why**, not the numbers: they are a click away, the
reasoning is not.

---

## 1. The 60-second version

> A pharma brand with 60 reps targets doctors by prescription volume. Volume
> can't see headroom, so I built an opportunity score from public Medicare
> data, and the back-test showed neither rule wins alone: opportunity wins on
> share, volume on absolute growth. A 50/50 blend captures 1.19× the share
> gains of volume while keeping 91% of its absolute growth, in a year the model
> never saw. Public data can't tell whether calls change prescribing, so I
> recommend holding 60 reps and running a 20% hold-out pilot scored on share
> points, which has 90% power at six months, against 19% if scored on fills.

## 2. The data

| Question | Answer |
|---|---|
| What data? | CMS Medicare Part D prescriber files (provider and drug level) and CMS Open Payments, 2022–2024, about 39 GB. 1.38M prescribers, 267k who write the DOAC class. |
| Biggest limitation? | **Part D is Medicare only.** No commercial or Medicaid volume, no sales, no call data. For a DOAC, Medicare is the core of the market (AF patients skew 65+), but a client would bring IQVIA prescription data and their own CRM call history. |
| What if the client says Part D is only 30% of their volume? | The ranking survives if a prescriber's Medicare mix is roughly stable, because it ranks *relative* headroom. What does not survive is the dollar value: scale it, or rerun on client data. I'd ask for one quarter of their data to check rank correlation before trusting it. |
| How do you know a meal is a "visit"? | I don't. A brand-named meal in Open Payments is the only public trace of a rep contact. It undercounts calls (most visits have no meal) and that is why nothing promotional is read as causal. |
| Small-cell suppression? | CMS hides counts under 11. I reconcile suppressed claims against totals and impute; `sql/analysis/10_suppression.sql` shows how much it hits small prescribers. |

## 3. Targeting and the back-test

| Question | Answer |
|---|---|
| What is "opportunity"? | What a strong comparable prescriber achieves (an 80th-percentile quantile regression on practice, panel and market features) minus what this prescriber gives the brand today. Headroom, not size. |
| Why τ = 0.8? | It's a tuning choice. Between 0.75 and 0.85 the ranking correlates ρ ≥ 0.988 with the baseline; even ±0.15 gives ρ 0.95. |
| How did you validate? | Fit on 2023 data, froze it, scored realised 2024 outcomes. Bootstrap intervals from 400 prescriber resamples. |
| Why the 50/50 blend and not a tuned weight? | A weight tuned on 2022→23 (0.7) clears the 90%-of-volume floor in only **2%** of bootstrap draws out of time; 50/50 clears it in **86%**. Tuning overfit one year. |
| Why a 90% floor? | It is a business constraint, not a statistic: the brand team won't accept a list that loses more than a tenth of absolute growth to chase share. I'd agree it with the client up front. |

## 4. The data-science layer

| Question | Answer |
|---|---|
| Your ML model "won". Why didn't you use it? | It won by picking tiny prescribers whose share bounces around (median 35 class fills). That's **regression to the mean**: prior-year share change correlates −0.56 with next year's. Low-share small prescribers drift up whoever calls. |
| What fixed it? | Not shrinkage alone. Empirical-Bayes shrinkage cut the noise in small prescribers' share change from 0.54 to 0.32 SD, but share genuinely varies. The fix was the **target**: predict brand-share growth × class volume (a fills-weighted value), which a micro-prescriber can't game. |
| Explain Empirical-Bayes shrinkage in one breath. | Fit a Beta prior per specialty from prescribers with enough data; each prescriber's share becomes (brand + a) / (fills + a + b). Tiny prescribers are pulled to their specialty mean, big ones barely move. |
| How good is the model, really? | Against **hindsight** (the best possible list, knowing 2024) the hybrid finds **53%** of the achievable value, the best ML model **58%**, random **11%**. A parametric-bootstrap noise ceiling is 98% of hindsight, so count noise isn't the limit — unrecorded behaviour change is. |
| So ML adds 5 points over a rule. Worth it? | Not on its own. That's the honest finding: a simple, explainable blend gets 90% of what ML gets, and a sales force will adopt a rule it understands. The ML earns its place as the benchmark that proves the rule is close to the ceiling. |
| Why conformal intervals? | The forecast needs honest ranges for planning. Quantile models under-covered out of time (88.4% vs 90% target); split-conformal calibration restored it (89.3%) with no distribution assumption. Hurdle AUC 0.87 for "still writes the brand". |

## 5. Causal inference (the hardest questions)

| Question | Answer |
|---|---|
| Does promotion work? | **Not identifiable from public data.** Promoted and unpromoted prescribers were already on different trends before the meal; once each prescriber's own pre-trend is controlled, the association is +0.65 share points [0.43, 0.87]. |
| Your README says paid prescribers were already gaining faster (+1.0 pt), but your placebo pre-period test says −0.70. Which is it? | Both: they're different groups. **Newly** paid prescribers (the matched-onset design) were already rising before their first payment. **All** meal recipients, including repeat ones, had just *lost* share: reps go back to prescribers they're losing (SQL Q8 shows the same raw pattern). Selection runs in both directions depending on who you look at, which is exactly why neither comparison can be read causally. |
| Explain double ML. | Y = θD + g(X) + e. Predict Y from X and D from X with flexible models, take residuals, regress residual on residual. **Cross-fitting** (fit on 4 folds, predict the 5th) stops the flexible model overfitting the rows it residualises, which is what keeps θ unbiased and the standard error valid. |
| Why DML over propensity matching? | Matching needs a handful of covariates and a good caliper; DML handles 25+ controls with a gradient-boosted nuisance and gives a valid SE. I ran matching too (in the response module); they agree in direction. |
| What's a robustness value of 1.1%? | Cinelli–Hazlett: an unobserved confounder explaining 1.1% of the residual variance of both treatment and outcome would erase the estimate. That's small: the estimate is **fragile**. I say so rather than hide it. |
| What did the falsification tests show? | Survives randomisation inference (p < 0.005); rises with dose (more meals, more effect). But meals from **unrelated companies** show about half the effect, so part of it is "rep-friendly prescriber", not this brand. Brand-specific effect: the lower half of the range. |
| The negative-control grade flipped between runs. Why? | A single 5-fold split put the ratio right on the half-size line. I now use the repeated-split median (Chernozhukov et al. 2018, §3.4) over 5 splits and publish the per-split range, so the grade doesn't depend on the seed. |
| The uplift model's ATE (1.30 pts) is double the DML θ (0.65). Contradiction? | Different estimands and populations. The DR learner clips propensity at 0.02–0.98 and 29% of prescribers sit outside good overlap, so inverse weighting pushes its average around; it's built to *rank* persuadables, not to estimate the average. The DML θ is the number I quote. |
| So what *would* prove it? | A randomised hold-out: 20% of target prescribers get no calls for six months. That's why the pilot is the recommendation. |

## 6. Business case and recommendation

| Question | Answer |
|---|---|
| Why not just hire reps? | Hiring pays only if a year of calls captures ≥ **1.72%** of remaining opportunity per prescriber. Public data can't tell us whether it does. Growing pays only above **1.48×** that break-even. |
| Where does $4.5M come from? | Value of information: across beliefs about call response, piloting then deciding is worth about $4.5M over two years against holding blind, and it has the **lowest worst-case regret** ($13.4M vs $20–61M for acting now). |
| Why score the pilot on share, not fills? | Fills are noisy at prescriber level (SD 196/yr vs a 7.5 effect); share points have far less noise. Same pilot: **90%** power on share vs **19%** on fills. Choosing the endpoint is a design decision worth more than any model. |
| Assumptions you'd challenge first? | Net price per fill ($231–346 range, sourced to CMS and KFF) and rep cost ($250k loaded, from a 2008 study inflated). Both drive the dollar figure, neither changes the ranking or the pilot logic. |
| What would you do in week one with the client? | Get their call history and IQVIA data; check whether opportunity ranks hold (rank correlation) on commercial volume; agree the guardrail; design the pilot randomisation with sales ops. |

## 7. Engineering

| Question | Answer |
|---|---|
| How does it run? | `python -m src.run`: a resumable 12-stage pipeline that skips stages whose inputs haven't changed. DuckDB SQL marts, pandas/scikit-learn models, FastAPI, React. |
| How do you know it's right? | 240 Python tests and 73 web tests, data contracts on every mart, CI that runs the full pipeline on synthetic data plus a Docker smoke test. 81% coverage. |
| 39 GB on a laptop with 1 GB free RAM? | Stream the CSVs to parquet, aggregate in DuckDB, and read only the columns and years each stage needs, in float32. |

## 8. What I'd do differently

1. Get client data before modelling; public data sets the ceiling.
2. Agree the business guardrail (the 90% floor) before the back-test, not after.
3. Fewer modules, sooner: the decision needed the back-test, the business case and the pilot design; the rest is assurance.

## 9. Questions an independent test raised (and the honest answers)

A six-persona test of the running app (layman, two students, tech lead, QA engineer, HR)
asked 939 questions. These are the ones an interviewer is most likely to ask too.

| Question | Answer |
|---|---|
| Why are the top nine targets pharmacists? | They write 5k–67k anticoagulant fills a year: these are anticoagulation-clinic pharmacists, who really do manage DOAC and warfarin patients, so they belong on the list. But reps can't detail a pharmacist the way they detail a cardiologist, so in a real deployment I'd route them to a separate pharmacy/medical-affairs channel rather than the rep call plan. The table now shows the CMS specialty ("Pharmacist"), not the model's peer group ("Other"). |
| "Achievable share" is 100% for almost everyone. Isn't that broken? | It's the model's weakest assumption, and I'd say so. The benchmark is the 75th percentile of brand share inside specialty × region; because most prescribers have few fills, their share is exactly 0 or 1, so the 75th percentile is 1.0 for ~96% of 2024 prescribers. Opportunity then reduces to "class volume not yet on brand". The back-test still shows the ranking orders realised growth, and the beta-binomial shrinkage in `src/ds/shrinkage.py` is the fix: compute the benchmark on shrunk shares (and fills-weighted), then rerun the back-test. |
| Why do some cardiologists show up under "Other"? | The specialty grouping in `src/sql/01_stg_prescribers.sql` misses some CMS spellings ("Hematology-Oncology", "Clinical Cardiac Electrophysiology", "Pulmonary Disease", "Hospitalist"). It only affects the peer group used for the benchmark. Next step: complete the mapping and rerun. |
| The 60-rep list is 8,870 in one place and 8,878 in another. Which is right? | Both. 8,878 is the list the call plan builds on the 2022→23 market, which the back-test scores on the 2024 holdout. 8,870 is the same rule applied to the latest data, i.e. the live list. Same rule, different year. |
| What did the test break? | `/brief?s=99` crashed the deck; unknown `/api/*` paths answered 200 HTML; a huge `page` gave a 500; CSV export streamed one row per chunk (50k rows took ~2 minutes); "Include non-targets" drew 54k rows at once; three pages scrolled sideways on a phone; the Targets NPI and name columns touched. All fixed, with regression tests for the API cases. |
| What's still open? | No auth or rate limiting (it's a single-tenant demo), no response compression, the Docker image installs unpinned dependencies while CI tests the lockfile, and jargon (decile, DiD, NDCG) has no in-app glossary — `docs/ba/KPI_DICTIONARY.md` covers the business terms. |
