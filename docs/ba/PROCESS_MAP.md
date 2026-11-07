# Process map: how a rep decides whom to call

GitHub renders the diagrams below (Mermaid).

## As-is

```mermaid
flowchart TD
    A[Annual: Sales Ops buys volume data] --> B[Rank prescribers by class volume]
    B --> C[Top deciles emailed to reps as a spreadsheet]
    C --> D{Rep plans the week}
    D -->|habit, relationships| E[Calls favourite high-volume prescribers]
    D -->|spreadsheet| F[Calls top-decile prescribers]
    E --> G[Call logged in CRM]
    F --> G
    G --> H[Quarterly: brand share reviewed nationally]
    H -->|share flat, cause unknown| A
```

**Pain points**

| # | Where | Problem | Cost |
|---|---|---|---|
| P1 | B | Volume can't see headroom: prescribers at 90% share rank first | Calls spent where nothing is left to win; the two rankings disagree by two or more deciles for 52% of prescribers |
| P2 | C | A static spreadsheet, refreshed yearly, with no reason per prescriber | Reps don't trust it and fall back on habit (E) |
| P3 | D | No territory logic: alphabetical-by-state alignment | Workload imbalance 106×; 80% of territories non-contiguous; 235 mi average travel |
| P4 | H | Share is reviewed, but nothing links calls to share | No one can say whether calls work, so headcount decisions are guesses |

## To-be

```mermaid
flowchart TD
    A[Quarterly: pipeline refreshes CMS + client data] --> B[Score: 50/50 opportunity + volume blend]
    B --> C[Territories: balanced, contiguous alignment]
    C --> D[Call List per territory, with reason and forecast]
    D --> R[20% of targets randomised to pilot hold-out]
    R --> E[Rep opens list on phone, or CRM upload via CSV]
    E --> F{Prescriber in hold-out?}
    F -->|yes| G[Not called for 6 months]
    F -->|no| H[Called at planned frequency]
    G --> I[Pilot readout: share change, called vs hold-out]
    H --> I
    I --> J{Response above break-even 1.72%?}
    J -->|well above, 1.48x+| K[Grow the force]
    J -->|around it| L[Hold 60 reps]
    J -->|below| M[Cut and redeploy]
    K --> A
    L --> A
    M --> A
```

**What changes**

| Pain point | Fix | Measured by |
|---|---|---|
| P1 | Blend ranking: 1.19× share capture, 91% of volume's absolute growth | Share capture, absolute capture |
| P2 | Weekly list with a plain-English reason and a forecast range | Rep adoption, reason coverage |
| P3 | Re-aligned territories | Imbalance 3.6×, contiguity 100%, travel 70 mi |
| P4 | Randomised hold-out turns calls into evidence | Pilot effect on share, 90% power at 6 months |
