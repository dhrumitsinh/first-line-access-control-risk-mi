# Dashboard build guide

## Page 1 — Executive overview

- KPI cards: Control Pass Rate, SLA Met Rate, First-Time-Right Rate and Average Processing Hours.
- Line chart: monthly request volume.
- Matrix: baseline versus enhanced movement.
- Management-action text box with the synthetic-data and causality caveats.

## Page 2 — Control effectiveness

- Bar chart: exception events by control.
- Table: control, severity, events, open exceptions and average remediation hours.
- Slicers: process version, product line, request type and requested scope.

## Page 3 — Service and workflow

- Request volume and SLA by request type.
- Open cases and ticket ageing.
- Drill-through table at request level.

## Page 4 — Change benefits

- Baseline and enhanced cards for exception rate, SLA, first-time-right and processing time.
- Show percentage-point change for rates and relative change only where the denominator is explicit.
- Display the statement: “Simulated association; not causal proof.”

## Page 5 — Data quality and UAT

- Reconciliation totals: 50,000 requests, 17,406 exception events and 12,325 tickets.
- Quality-test status and metric definitions.
- Outstanding action: confirm visual interactions in Power BI Desktop.

## Acceptance checks

1. Every card reconciles to `docs/metrics_summary.json`.
2. Exception rate uses distinct requests, not event count.
3. SLA denominator contains completed requests only.
4. Filters propagate from dimensions in one direction.
5. No visual describes an exception as fraud or misconduct.

