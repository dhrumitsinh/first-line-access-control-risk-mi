# First-Line Access Control & Risk MI

An independent analytics portfolio case study showing how operational access-request data can be converted into control insight, management information (MI), and change-benefit tracking.

> **Confidentiality:** every record, organisation, rule threshold and result in this repository is synthetic. No employer, customer or production-system data is included. An exception is an indicator requiring review—not evidence of fraud or misconduct.

## Executive summary

The project models 50,000 synthetic access requests across a baseline process (Jan–Jun 2025) and an enhanced process (Jul–Dec 2025). It separates request-level exception rates from exception-event workload, applies six documented control rules and provides SQL, Excel and Power BI-ready reporting assets.

| Simulated measure | Baseline | Enhanced | Movement |
|---|---:|---:|---:|
| Control exception rate | 38.3% | 20.7% | 45.8% lower |
| Control pass rate | 61.7% | 79.3% | +17.5 pp |
| SLA met rate | 89.0% | 96.1% | +7.1 pp |
| First-time-right rate | 74.7% | 87.0% | +12.3 pp |
| Average processing hours | 21.7 | 15.8 | 27.0% lower |

These are designed results for demonstrating benefits tracking; they are not causal or operational-performance claims.

## Management question

How can an operational team determine whether access requests are authorised, appropriately scoped, completed promptly and improving after a control change?

## Analytical design

- **Grain:** one row per access request, with separate fact tables for control-exception events and technical tickets.
- **Scale:** 50,000 requests, 17,406 exception events, 12,325 technical tickets, 300 firms, 2,500 advisers and 60 agencies.
- **Controls:** authority evidence, permission scope, removal timeliness, repeat amendments, enhanced unrestricted checks and ticket ageing.
- **Assurance:** twelve automated checks cover uniqueness, completeness, relationships, timestamps, flags and aggregate reconciliation.
- **Model:** star-schema design, Power Query setup and a DAX measure library for Power BI Desktop.

## Repository map

- `data/` — synthetic dimensions, request facts, exception facts, ticket facts, summaries and SQLite database.
- `sql/` — schema, reporting views, quality checks and management analysis queries.
- `docs/Access_Control_MI_Control_Pack.xlsx` — formula-linked dashboards, KPI definitions, control matrix, UAT and RAID log.
- `docs/First_Line_Access_Control_Risk_MI_Case_Study.pdf` — concise analytical case study.
- `powerbi/` — model specification, Power Query setup, DAX measures, theme and build guide.
- `presentation/` — six-slide interview walkthrough.
- `scripts/` — reproducible data generator and validation suite.
- `images/` — dashboard previews generated from the Excel control pack.

## Quick start

1. Read the [case study](docs/First_Line_Access_Control_Risk_MI_Case_Study.pdf).
2. Open the [Excel control pack](docs/Access_Control_MI_Control_Pack.xlsx).
3. Review `sql/02_reporting_views.sql` and `sql/03_data_quality_checks.sql`.
4. Build the report in Power BI Desktop using `powerbi/dashboard_build_guide.md`.
5. Run `python scripts/validate_project.py` to reconcile the public package.

## Current status

The data, SQL, Excel control pack, model specification, Power Query instructions, DAX measures, case study and interview deck are complete. The supplied assets are Power BI-ready; a native `.pbix` file is intentionally not claimed or included.

## Skills demonstrated

SQL, relational modelling, data quality, Excel/Power Query design, DAX, Power BI report specification, MI design, access governance, first-line controls, requirements definition, UAT, RAID management and senior-stakeholder communication.

