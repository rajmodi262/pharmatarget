# KPI dictionary

One definition per metric, so the brand team, Sales Ops and analytics argue
about results, not about what a number means. Shares are always **ratios of
sums** (total brand fills ÷ total class fills), never averages of
prescriber-level ratios, unless stated.

| KPI | Definition | Formula | Grain | Source | Owner | Target / use |
|---|---|---|---|---|---|---|
| Class fills | 30-day-equivalent DOAC prescriptions | Σ fills of apixaban, rivaroxaban, dabigatran, edoxaban, warfarin | Prescriber × year | CMS Part D drug file | Analytics | Market size |
| Brand fills | Same, for the focus brand only | Σ focus-brand fills | Prescriber × year | CMS Part D | Analytics | — |
| Brand share | Brand's slice of the class | Brand fills ÷ class fills | Any roll-up | Derived | Brand lead | Grow YoY |
| Share change (pts) | Year-on-year change in share | Share(t) − share(t−1), × 100 | Prescriber or roll-up | Derived | Brand lead | — |
| Shrunk share | Share pulled toward the specialty mean in proportion to how little data there is | (brand + a) ÷ (class + a + b), Beta prior per specialty | Prescriber | `src/ds/shrinkage.py` | Analytics | Modelling input |
| Opportunity | Unrealised brand fills: what a strong comparable prescriber achieves minus today | Potential class fills × achievable share − brand fills | Prescriber | `hcp_scored` | Analytics | Ranking input |
| Share capture | How much of next year's share growth a target list catches | Σ share gains on list ÷ Σ share gains of all prescribers | List | Back-test | Analytics | Hybrid ≥ 1.15× volume |
| Absolute capture | Same for branded-fill growth | Σ fill gains on list ÷ Σ fill gains, all | List | Back-test | Analytics | ≥ 90% of volume list (guardrail) |
| Value capture @k | Share of the total value gain caught by the top k | Σ (shrunk share gain × class fills) on top k ÷ total | List, k = 8,878 | `src/ds/evaluation.py` | Analytics | Model selection |
| Share of achievable max | Value capture against perfect hindsight | Value capture ÷ hindsight capture | List | `src/ds/ceiling.py` | Analytics | Hybrid 53%, best model 58% |
| Workload | Calls a territory needs per year | Σ prescribers × planned call frequency | Territory | `territory_assignments` | Sales Ops | Balanced |
| Workload imbalance | Spread between the heaviest and lightest territory | Max workload ÷ min workload | Alignment | Territory model | Sales Ops | ≤ 4× (now 3.6×) |
| Workload CV | Relative spread of all territories | SD(workload) ÷ mean(workload) | Alignment | Territory model | Sales Ops | ≤ 0.15 (now 0.129) |
| Contiguity | Territories that are one connected area | Contiguous territories ÷ all | Alignment | Territory model | Sales Ops | 100% |
| Travel distance | Mean distance from a rep's base to their prescribers | Mean great-circle miles | Territory | Territory model | Sales Ops | Minimise (now 70 mi) |
| Rep adoption | Calls made to listed targets | Calls to targets ÷ all calls | Rep × week | Client CRM | District manager | ≥ 80% by month 3 |
| Reason coverage | Listed prescribers with a model reason | Prescribers with reason ÷ listed | Territory | `ds_explanations` | Analytics | 100% of top 150 |
| Hold-out contamination | Pilot control prescribers who were called | Called hold-out ÷ hold-out | Pilot × week | Client CRM | Sales Ops | 0 |
| Pilot effect (primary endpoint) | Difference in share change, called vs hold-out | Δshare(called) − Δshare(hold-out), pts | Pilot | Pilot readout | Brand lead | Decide hire/hold/cut |
| Break-even response | Call response at which today's force exactly pays | Opportunity captured per prescriber-year at which contribution = cost | Force | `src/models/sizing.py` | Finance | 1.72% |
| Net revenue per fill | Price after rebates per 30-day fill | WAC × (1 − gross-to-net) | Brand | `config/economics.yaml` | Finance | Assumption, sourced |

## Rules that stop KPI arguments

1. **Ratios of sums.** A 2-fill prescriber at 100% share must not weigh as much as a 2,000-fill one.
2. **Same population for comparisons.** Lists are compared at the same size (8,878, the 60-rep capacity).
3. **Out-of-time only.** A capture metric is quoted only on a year the model did not see.
4. **Label the evidence.** Every KPI in a deck carries BACK-TESTED, ARITHMETIC or SCENARIO.
