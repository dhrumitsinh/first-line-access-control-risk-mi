from __future__ import annotations

import csv
import json
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def rows(name: str) -> list[dict]:
    with (DATA / name).open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


requests = rows("fact_access_requests.csv")
exceptions = rows("fact_control_exceptions.csv")
tickets = rows("fact_it_tickets.csv")
monthly = rows("monthly_kpi_summary.csv")
controls = rows("control_exception_summary.csv")

request_ids = {r["request_id"] for r in requests}
checks = {
    "request_count": len(requests) == 50000,
    "unique_request_ids": len(request_ids) == len(requests),
    "exception_count": len(exceptions) == 17406,
    "ticket_count": len(tickets) == 12325,
    "exception_request_links": all(r["request_id"] in request_ids for r in exceptions),
    "ticket_request_links": all(r["request_id"] in request_ids for r in tickets),
    "sla_requires_completion": all(not (r["sla_met_flag"] == "1" and r["completed_flag"] != "1") for r in requests),
    "case_state_reconciles": all(int(r["open_case_flag"]) + int(r["completed_flag"]) == 1 for r in requests),
    "monthly_requests_reconcile": sum(int(r["total_requests"]) for r in monthly) == 50000,
    "monthly_exceptions_reconcile": sum(int(r["exception_requests"]) for r in monthly) == sum(int(r["has_control_exception"]) for r in requests),
    "control_events_reconcile": sum(int(r["exception_events"]) for r in controls) == 17406,
    "metrics_file_present": (ROOT / "docs/metrics_summary.json").exists(),
}

with sqlite3.connect(DATA / "synthetic_control_mi.sqlite") as con:
    checks["sqlite_request_count"] = con.execute("SELECT COUNT(*) FROM fact_access_requests").fetchone()[0] == 50000

failed = [name for name, passed in checks.items() if not passed]
print(json.dumps({"checks": checks, "failed": failed}, indent=2))
raise SystemExit(1 if failed else 0)
