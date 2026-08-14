# Power BI model specification

## Grain

- `FactAccessRequests`: one row per synthetic request.
- `FactControlExceptions`: one row per triggered control event.
- `FactITTickets`: one row per technical ticket.

## Relationships

- `DimDate[date]` 1:* `FactAccessRequests[request_date]`
- `DimFirm[firm_id]` 1:* `FactAccessRequests[firm_id]`
- `DimAdviser[adviser_id]` 1:* `FactAccessRequests[adviser_id]`
- `DimAgency[agency_id]` 1:* `FactAccessRequests[agency_id]`
- `FactAccessRequests[request_id]` 1:* `FactControlExceptions[request_id]`
- `DimControlRule[control_id]` 1:* `FactControlExceptions[control_id]`
- `FactAccessRequests[request_id]` 1:* `FactITTickets[request_id]`

Use single-direction filtering from dimensions to facts. Keep request-level rates on `FactAccessRequests`; use exception-event counts only for workload and remediation reporting.

## Recommended pages

1. Executive overview
2. Control effectiveness
3. Service and workflow
4. Change-benefit tracking
5. Data quality and UAT

