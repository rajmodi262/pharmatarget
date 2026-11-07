# Business requirements: rep Call List

| | |
|---|---|
| Product | PharmaTarget Call List (`/app/calls`, `/api/calllist`) |
| Sponsor | VP Sales, Northwind Pharma (fictional client) |
| Business owner | Director, Sales Operations |
| Version | 1.0 · status: delivered, in UAT |
| Related | [Charter](../../CHARTER.md) · [KPI dictionary](KPI_DICTIONARY.md) · [Process map](PROCESS_MAP.md) · [RACI and stakeholders](STAKEHOLDERS_RACI.md) · [UAT](UAT.md) |

## 1. Problem statement

Each of the 60 reps builds their own weekly plan from a volume-ranked
spreadsheet issued once a year. The list ranks prescribers by how much of the
class they write, so reps spend calls on high-volume prescribers already at
80–90% brand share, where there is little left to win. Sales Ops has no way to
check whether a rep's plan follows the national targeting strategy, and nobody
can tell a rep *why* a prescriber is on the list.

## 2. Business objectives

| # | Objective | Measure (see KPI dictionary) | Target |
|---|---|---|---|
| O1 | Point calls at prescribers with headroom, without giving up volume | Share capture vs volume list; absolute capture vs volume list | ≥ 1.15×; ≥ 90% |
| O2 | Give every rep a list they can act on this week | Rep adoption: share of calls made to listed targets | ≥ 80% by month 3 |
| O3 | Make the list explainable | Share of listed prescribers with a stated reason | 100% of top 150 |
| O4 | Prepare a clean pilot | Hold-out prescribers called during the pilot | 0 |

## 3. Scope

**In scope.** A ranked list per territory; a reason per prescriber; a 2025
forecast range; CSV export for CRM upload; print layout; phone layout.

**Out of scope (v1).** Writing back to the CRM; call scheduling and routing;
sample allocation; non-Medicare volume; rep-level performance dashboards.

## 4. Users

| Persona | Need | Frequency |
|---|---|---|
| Field rep | "Who do I see this week, and what do I say?" | Weekly, often on a phone |
| District manager | "Is my team calling the right people?" | Weekly |
| Sales Ops analyst | "Load the lists into the CRM; keep the pilot hold-out clean" | Quarterly refresh |
| Brand lead | "Is the strategy being executed?" | Monthly |

## 5. User stories and acceptance criteria

**US-1 Choose my territory.** *As a rep, I want to pick my territory so I see
only my prescribers.*
- Given the 60-rep alignment, when I open the Call List, then I can choose any of the 60 territories, each showing its prescriber and target counts.
- Given I pick territory 12, when I share the URL, then a colleague opening it sees territory 12 (`?t=12`).

**US-2 See who to call first.** *As a rep, I want my prescribers in priority order.*
- Given a territory, then targets are listed before non-targets, and within each group by opportunity, highest first.
- Given "targets only" is on (default), then non-targets are hidden; turning it off (`&all=1`) shows everyone.

**US-3 Know why.** *As a rep, I want one plain-English reason per prescriber so I can open the conversation.*
- Given a prescriber in the explained set, then the row shows the top driver in words (for example "Specialty: Cardiology (×2.36)"), with raw values shown in readable units (claims, percentages), not model scales.
- Given a prescriber outside the explained set, then no reason is shown, rather than an invented one.

**US-4 Plan with a range, not a point.** *As a district manager, I want a forecast range.*
- Given a prescriber, then the 2025 branded-fill forecast is shown as low–high with the probability they still write the brand.

**US-5 Take it into the CRM.** *As a Sales Ops analyst, I want a CSV of the list.*
- Given a territory, when I click CSV, then I get one row per prescriber with NPI, name, city, specialty, priority, opportunity, reason and forecast, honouring the current filters.

**US-6 Use it in the car.** *As a rep, I want it to work on my phone and on paper.*
- Given a 375 px-wide screen, then the table becomes cards with no horizontal scroll.
- Given Print, then navigation is hidden and the list fits A4/Letter.

**US-7 Accessible to everyone.** *As any user, I want to use it with a keyboard or screen reader.*
- All text meets WCAG 2.1 AA contrast; the prescriber drawer traps focus and returns it on close.

## 6. Business rules

| # | Rule | Source |
|---|---|---|
| BR-1 | A target is a prescriber selected by the 50/50 hybrid ranking within the 60-rep capacity (8,878 prescribers nationally). | `src/models/opportunity.py`, back-test |
| BR-2 | Each ZIP3 belongs to exactly one territory; territories are contiguous. | `src/models/territory.py` |
| BR-3 | Call frequency follows the call-plan matrix (opportunity tier × volume tier). | `hcp_call_plan` |
| BR-4 | Pilot hold-out prescribers (20%, randomised within territory) are flagged and must not be called for six months. | Pilot design |
| BR-5 | No prescriber appears with a reason that the model did not produce. | US-3 |

## 7. Non-functional requirements

| Area | Requirement |
|---|---|
| Performance | Territory list returns in < 1 s; first page load < 3 s on 4G |
| Availability | Business hours, read-only; data refreshed quarterly |
| Privacy | Public CMS data only; no patient-level data; no PHI |
| Traceability | Every API response carries `X-Request-ID`; `/api/health` reports pipeline run and version |

## 8. Assumptions, constraints, risks

| Type | Item | Mitigation |
|---|---|---|
| Assumption | Medicare Part D ranks prescribers similarly to total volume | Validate on one quarter of client IQVIA data before rollout |
| Constraint | Public data has no call history | Pilot measures call response directly |
| Risk | Reps ignore the list and keep calling favourites | DM weekly review against KPI O2; reason text to build trust |
| Risk | Hold-out contamination | Hold-out flag in CRM; weekly audit (KPI O4) |
