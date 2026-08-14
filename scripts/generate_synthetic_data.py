from __future__ import annotations

import csv
import json
import math
import random
import sqlite3
from collections import defaultdict, deque
from datetime import date, timedelta
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
RNG = random.Random(154916)

for folder in ["data", "docs", "images", "powerbi", "presentation", "scripts", "sql"]:
    (PROJECT / folder).mkdir(parents=True, exist_ok=True)


MONTHLY = [
    ("2025-01", "Baseline", 4497, 3792, 143, 1700, 1576, 3865, 4354, 3369, 21.7),
    ("2025-02", "Baseline", 3836, 3245, 124, 1480, 1333, 3297, 3712, 2849, 21.6),
    ("2025-03", "Baseline", 4012, 3360, 161, 1532, 1391, 3446, 3851, 3020, 21.5),
    ("2025-04", "Baseline", 4150, 3472, 153, 1585, 1430, 3561, 3997, 3071, 21.9),
    ("2025-05", "Baseline", 4173, 3498, 135, 1620, 1469, 3601, 4038, 3087, 21.7),
    ("2025-06", "Baseline", 4014, 3388, 137, 1534, 1366, 3430, 3877, 3037, 21.9),
    ("2025-07", "Enhanced", 4410, 4042, 82, 899, 783, 4157, 4328, 3849, 15.8),
    ("2025-08", "Enhanced", 3949, 3606, 80, 818, 716, 3741, 3869, 3437, 15.9),
    ("2025-09", "Enhanced", 4206, 3849, 77, 865, 766, 3971, 4129, 3665, 15.6),
    ("2025-10", "Enhanced", 4360, 4003, 70, 893, 784, 4105, 4290, 3765, 15.8),
    ("2025-11", "Enhanced", 3898, 3550, 78, 806, 726, 3675, 3820, 3406, 15.8),
    ("2025-12", "Enhanced", 4495, 4091, 81, 972, 851, 4229, 4414, 3909, 16.0),
]

TYPE_TARGETS = {
    "Baseline": {
        "Amendment": dict(total=9190, exceptions=3685, sla=8247, completed=8855, avg=26.1),
        "New Access": dict(total=9553, exceptions=2896, sla=9067, completed=9237, avg=18.6),
        "Removal": dict(total=5939, exceptions=2870, sla=3886, completed=5737, avg=20.0),
    },
    "Enhanced": {
        "Amendment": dict(total=9393, exceptions=2079, sla=9149, completed=9239, avg=19.1),
        "New Access": dict(total=9946, exceptions=1558, sla=9711, completed=9735, avg=13.6),
        "Removal": dict(total=5979, exceptions=1616, sla=5018, completed=5876, avg=14.5),
    },
}

CONTROL_TARGETS = [
    ("CTRL-01", "Authority evidence complete", "High", 9083, 1231, 10.3),
    ("CTRL-03", "Removal within target", "High", 3014, 411, 10.2),
    ("CTRL-02", "Scope within authority", "High", 2536, 310, 10.5),
    ("CTRL-04", "Repeat amendment monitoring", "Medium", 1655, 209, 7.9),
    ("CTRL-05", "Enhanced unrestricted check", "High", 668, 96, 10.3),
    ("CTRL-06", "IT ticket ageing review", "Medium", 450, 73, 8.0),
]


def write_csv(path: Path, rows: list[dict], fieldnames: list[str] | None = None) -> None:
    if not rows:
        raise ValueError(f"No rows supplied for {path}")
    names = fieldnames or list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=names)
        writer.writeheader()
        writer.writerows(rows)


def allocate_transport(row_totals: list[int], col_totals: list[int], capacities: list[list[int]]) -> list[list[int]]:
    if sum(row_totals) != sum(col_totals):
        raise ValueError((row_totals, col_totals))
    nr, nc = len(row_totals), len(col_totals)
    source, row0, col0, sink = 0, 1, 1 + nr, 1 + nr + nc
    n = sink + 1
    cap = [[0] * n for _ in range(n)]
    flow = [[0] * n for _ in range(n)]
    for i, total in enumerate(row_totals):
        cap[source][row0 + i] = total
    for i in range(nr):
        for j in range(nc):
            cap[row0 + i][col0 + j] = capacities[i][j]
    for j, total in enumerate(col_totals):
        cap[col0 + j][sink] = total

    total_flow = 0
    while True:
        parent = [-1] * n
        parent[source] = source
        queue = deque([source])
        while queue and parent[sink] < 0:
            u = queue.popleft()
            for v in range(n):
                if parent[v] < 0 and cap[u][v] - flow[u][v] > 0:
                    parent[v] = u
                    queue.append(v)
        if parent[sink] < 0:
            break
        aug = 10**18
        v = sink
        while v != source:
            u = parent[v]
            aug = min(aug, cap[u][v] - flow[u][v])
            v = u
        v = sink
        while v != source:
            u = parent[v]
            flow[u][v] += aug
            flow[v][u] -= aug
            v = u
        total_flow += aug
    if total_flow != sum(row_totals):
        raise ValueError("No feasible allocation")
    return [[flow[row0 + i][col0 + j] for j in range(nc)] for i in range(nr)]


def distribute(total: int, capacities: list[int]) -> list[int]:
    available = sum(capacities)
    raw = [total * c / available for c in capacities]
    values = [min(c, math.floor(x)) for c, x in zip(capacities, raw)]
    remainder = total - sum(values)
    order = sorted(range(len(values)), key=lambda i: (raw[i] - values[i], capacities[i] - values[i]), reverse=True)
    while remainder:
        progressed = False
        for i in order:
            if values[i] < capacities[i] and remainder:
                values[i] += 1
                remainder -= 1
                progressed = True
        if not progressed:
            raise ValueError("Distribution capacity exhausted")
    return values


def allocate_proportional(row_totals: list[int], col_totals: list[int]) -> list[list[int]]:
    remaining = col_totals[:]
    matrix = []
    for row_total in row_totals[:-1]:
        remaining_total = sum(remaining)
        raw = [row_total * value / remaining_total for value in remaining]
        row = [min(remaining[j], math.floor(raw[j])) for j in range(len(remaining))]
        remainder = row_total - sum(row)
        order = sorted(
            range(len(remaining)),
            key=lambda j: (raw[j] - row[j], remaining[j] - row[j]),
            reverse=True,
        )
        while remainder:
            for j in order:
                if row[j] < remaining[j] and remainder:
                    row[j] += 1
                    remainder -= 1
        matrix.append(row)
        remaining = [remaining[j] - row[j] for j in range(len(remaining))]
    matrix.append(remaining)
    if [sum(row) for row in matrix] != row_totals:
        raise ValueError("Proportional row reconciliation failed")
    if [sum(matrix[i][j] for i in range(len(matrix))) for j in range(len(col_totals))] != col_totals:
        raise ValueError("Proportional column reconciliation failed")
    return matrix


def cell_hour_means(counts: list[list[int]], row_avgs: list[float], col_avgs: list[float]) -> list[list[float]]:
    import numpy as np

    nr, nc = len(counts), len(counts[0])
    a = []
    b = []
    for i in range(nr):
        row = [0.0] * (nr * nc)
        for j in range(nc):
            row[i * nc + j] = counts[i][j]
        a.append(row)
        b.append(row_avgs[i] * sum(counts[i]))
    for j in range(nc - 1):
        row = [0.0] * (nr * nc)
        for i in range(nr):
            row[i * nc + j] = counts[i][j]
        a.append(row)
        b.append(col_avgs[j] * sum(counts[i][j] for i in range(nr)))
    a = np.array(a, dtype=float)
    b = np.array(b, dtype=float)
    base = np.array([col_avgs[j] for i in range(nr) for j in range(nc)], dtype=float)
    correction = a.T @ np.linalg.pinv(a @ a.T) @ (b - a @ base)
    result = base + correction
    return [[float(result[i * nc + j]) for j in range(nc)] for i in range(nr)]


def month_dates(year_month: str) -> list[date]:
    year, month = map(int, year_month.split("-"))
    start = date(year, month, 1)
    end = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
    return [start + timedelta(days=i) for i in range((end - start).days)]


firms = []
for i in range(1, 301):
    firms.append({
        "firm_id": f"F{i:04d}",
        "firm_name": f"Synthetic Advisory Firm {i:03d}",
        "legal_structure": ["Limited Company", "LLP", "Partnership"][i % 3],
        "firm_risk_band": ["Low", "Medium", "Medium", "High"][i % 4],
        "region": ["Scotland", "North", "Midlands", "South", "London"][i % 5],
    })

advisers = []
roles = ["Adviser", "Supervisor", "Director", "Partner"]
for i in range(1, 2501):
    advisers.append({
        "adviser_id": f"A{i:05d}",
        "firm_id": f"F{((i - 1) % 300) + 1:04d}",
        "authority_role": roles[i % len(roles)],
        "active_status": "Active" if i % 29 else "Inactive",
    })

agencies = []
products = ["Pensions", "Investments", "Insurance"]
for i in range(1, 61):
    agencies.append({
        "agency_id": f"AG{i:03d}",
        "agency_name": f"Synthetic Agency {i:02d}",
        "product_line": products[(i - 1) % 3],
    })

dates = []
current = date(2025, 1, 1)
while current <= date(2025, 12, 31):
    dates.append({
        "date": current.isoformat(),
        "year_month": current.strftime("%Y-%m"),
        "month_name": current.strftime("%b"),
        "quarter": f"Q{((current.month - 1) // 3) + 1}",
        "weekday": current.strftime("%A"),
    })
    current += timedelta(days=1)

write_csv(PROJECT / "data/dim_firm.csv", firms)
write_csv(PROJECT / "data/dim_adviser.csv", advisers)
write_csv(PROJECT / "data/dim_agency.csv", agencies)
write_csv(PROJECT / "data/dim_date.csv", dates)
write_csv(PROJECT / "data/dim_control_rule.csv", [
    {
        "control_id": cid,
        "control_name": name,
        "severity": severity,
        "control_objective": {
            "CTRL-01": "Prevent changes without sufficient authority evidence",
            "CTRL-02": "Prevent broader access than supported by the instruction",
            "CTRL-03": "Limit access following a removal instruction",
            "CTRL-04": "Identify unstable or unusual amendment patterns",
            "CTRL-05": "Apply enhanced checking to broader permissions",
            "CTRL-06": "Identify unresolved technical amendments",
        }[cid],
    }
    for cid, name, severity, *_ in CONTROL_TARGETS
])

request_records = []
request_index = 1
types = ["Amendment", "New Access", "Removal"]
cell_records: dict[tuple[str, int, int], list[dict]] = {}

for process in ["Baseline", "Enhanced"]:
    month_rows = [row for row in MONTHLY if row[1] == process]
    request_matrix = allocate_proportional(
        [row[2] for row in month_rows],
        [TYPE_TARGETS[process][t]["total"] for t in types],
    )
    exception_matrix = allocate_transport(
        [row[5] for row in month_rows],
        [TYPE_TARGETS[process][t]["exceptions"] for t in types],
        request_matrix,
    )
    completed_matrix = allocate_proportional(
        [row[8] for row in month_rows],
        [TYPE_TARGETS[process][t]["completed"] for t in types],
    )
    if any(completed_matrix[i][j] > request_matrix[i][j] for i in range(len(month_rows)) for j in range(len(types))):
        raise ValueError("Completed allocation exceeds request volume")
    sla_matrix = allocate_transport(
        [row[7] for row in month_rows],
        [TYPE_TARGETS[process][t]["sla"] for t in types],
        completed_matrix,
    )
    means = cell_hour_means(
        request_matrix,
        [row[10] for row in month_rows],
        [TYPE_TARGETS[process][t]["avg"] for t in types],
    )

    for mi, month in enumerate(month_rows):
        approved_alloc = distribute(month[3], request_matrix[mi])
        high_risk_alloc = distribute(month[6], request_matrix[mi])
        ftr_alloc = distribute(month[9], request_matrix[mi])
        available_dates = month_dates(month[0])
        for ti, request_type in enumerate(types):
            total = request_matrix[mi][ti]
            rows = []
            for k in range(total):
                adviser = advisers[(request_index * 37) % len(advisers)]
                agency = agencies[(request_index * 11) % len(agencies)]
                requested_scope = "Unrestricted" if request_index % 5 == 0 else "Restricted"
                record = {
                    "request_id": f"REQ-{request_index:06d}",
                    "request_date": available_dates[k % len(available_dates)].isoformat(),
                    "year_month": month[0],
                    "process_version": process,
                    "request_type": request_type,
                    "firm_id": adviser["firm_id"],
                    "adviser_id": adviser["adviser_id"],
                    "agency_id": agency["agency_id"],
                    "product_line": agency["product_line"],
                    "requested_scope": requested_scope,
                    "authority_role": adviser["authority_role"],
                    "verification_method": ["Public register", "Firm record", "Supervisor evidence"][request_index % 3],
                    "evidence_status": "Complete",
                    "outcome": "Approved",
                    "approved_flag": 0,
                    "open_case_flag": 0,
                    "has_control_exception": 0,
                    "high_exception_count": 0,
                    "sla_met_flag": 0,
                    "completed_flag": 0,
                    "first_time_right_flag": 0,
                    "processing_hours": round(means[mi][ti], 3),
                }
                rows.append(record)
                request_records.append(record)
                request_index += 1
            RNG.shuffle(rows)
            for idx, row in enumerate(rows):
                row["approved_flag"] = int(idx < approved_alloc[ti])
                row["outcome"] = "Approved" if row["approved_flag"] else "Requirements requested"
                row["completed_flag"] = int(idx < completed_matrix[mi][ti])
                row["open_case_flag"] = 1 - row["completed_flag"]
                row["sla_met_flag"] = int(idx < sla_matrix[mi][ti])
                row["has_control_exception"] = int(idx < exception_matrix[mi][ti])
                row["first_time_right_flag"] = int(idx < ftr_alloc[ti])
                if row["has_control_exception"]:
                    row["evidence_status"] = "Incomplete" if idx % 3 else "Inconsistent"
            cell_records[(process, mi, ti)] = rows

request_records.sort(key=lambda r: r["request_id"])

# Assign exact control-event and open-event totals to exception requests.
exception_request_ids = [r["request_id"] for r in request_records if r["has_control_exception"]]
control_tokens = []
for cid, _name, _severity, events, _open, _avg in CONTROL_TARGETS:
    control_tokens.extend([cid] * events)
RNG.shuffle(control_tokens)
exception_records = []
event_controls_by_request = defaultdict(set)
for i, cid in enumerate(control_tokens):
    request_id = exception_request_ids[i % len(exception_request_ids)]
    if cid in event_controls_by_request[request_id]:
        swap_at = None
        for j in range(i + 1, min(len(control_tokens), i + 5000)):
            alternative = control_tokens[j]
            alt_request = exception_request_ids[j % len(exception_request_ids)]
            if alternative not in event_controls_by_request[request_id] and cid not in event_controls_by_request[alt_request]:
                swap_at = j
                break
        if swap_at is not None:
            control_tokens[i], control_tokens[swap_at] = control_tokens[swap_at], control_tokens[i]
            cid = control_tokens[i]
    event_controls_by_request[request_id].add(cid)
    exception_records.append({"request_id": request_id, "control_id": cid})

control_lookup = {row[0]: row for row in CONTROL_TARGETS}
open_remaining = {row[0]: row[4] for row in CONTROL_TARGETS}
request_date_lookup = {r["request_id"]: r["request_date"] for r in request_records}
for i, event in enumerate(exception_records, start=1):
    cid = event["control_id"]
    severity = control_lookup[cid][2]
    is_open = open_remaining[cid] > 0
    if is_open:
        open_remaining[cid] -= 1
    event.update({
        "exception_id": f"EXC-{i:06d}",
        "severity": severity,
        "detected_date": request_date_lookup[event["request_id"]],
        "remediation_status": "Open" if is_open else "Remediated",
        "remediation_hours": control_lookup[cid][5],
    })

request_lookup = {r["request_id"]: r for r in request_records}
for event in exception_records:
    if event["severity"] == "High":
        request_lookup[event["request_id"]]["high_exception_count"] += 1

# Create 12,325 linked technical tickets.
amendments = [r for r in request_records if r["request_type"] == "Amendment"]
RNG.shuffle(amendments)
ticket_records = []
for i, request in enumerate(amendments[:12325], start=1):
    age = round(8 + (i * 17 % 113) + (i % 10) / 10, 1)
    ticket_records.append({
        "ticket_id": f"TKT-{i:06d}",
        "request_id": request["request_id"],
        "created_date": request["request_date"],
        "ticket_status": "Open" if i % 13 == 0 else "Completed",
        "ticket_age_hours": age,
        "ticket_sla_met_flag": int(age <= 72),
    })

request_fields = [
    "request_id", "request_date", "year_month", "process_version", "request_type", "firm_id", "adviser_id",
    "agency_id", "product_line", "requested_scope", "authority_role", "verification_method", "evidence_status",
    "outcome", "approved_flag", "open_case_flag", "has_control_exception", "high_exception_count", "sla_met_flag",
    "completed_flag", "first_time_right_flag", "processing_hours",
]
write_csv(PROJECT / "data/fact_access_requests.csv", request_records, request_fields)
write_csv(PROJECT / "data/fact_control_exceptions.csv", exception_records, [
    "exception_id", "request_id", "control_id", "severity", "detected_date", "remediation_status", "remediation_hours"
])
write_csv(PROJECT / "data/fact_it_tickets.csv", ticket_records)

monthly_rows = []
for ym, process, total, approved, open_cases, exceptions, high_risk, sla, completed, ftr, avg_hours in MONTHLY:
    monthly_rows.append({
        "year_month": ym,
        "process_version": process,
        "total_requests": total,
        "approved_requests": approved,
        "open_cases": open_cases,
        "exception_requests": exceptions,
        "high_risk_requests": high_risk,
        "sla_met_requests": sla,
        "completed_requests": completed,
        "first_time_right_requests": ftr,
        "avg_processing_hours": avg_hours,
        "approval_rate": approved / total,
        "exception_rate": exceptions / total,
        "control_pass_rate": 1 - exceptions / total,
        "sla_met_rate": sla / completed,
        "first_time_right_rate": ftr / total,
    })
write_csv(PROJECT / "data/monthly_kpi_summary.csv", monthly_rows)

request_type_rows = []
for process in ["Baseline", "Enhanced"]:
    for request_type in types:
        values = TYPE_TARGETS[process][request_type]
        request_type_rows.append({
            "request_type": request_type,
            "process_version": process,
            "total_requests": values["total"],
            "exception_requests": values["exceptions"],
            "sla_met_requests": values["sla"],
            "completed_requests": values["completed"],
            "avg_processing_hours": values["avg"],
            "exception_rate": values["exceptions"] / values["total"],
            "sla_met_rate": values["sla"] / values["completed"],
        })
write_csv(PROJECT / "data/request_type_summary.csv", request_type_rows)

control_rows = []
for cid, _name, severity, events, open_count, avg_hours in CONTROL_TARGETS:
    control_rows.append({
        "control_id": cid,
        "severity": severity,
        "exception_events": events,
        "open_exceptions": open_count,
        "avg_remediation_hours": avg_hours,
    })
write_csv(PROJECT / "data/control_exception_summary.csv", control_rows)

baseline = [r for r in MONTHLY if r[1] == "Baseline"]
enhanced = [r for r in MONTHLY if r[1] == "Enhanced"]

def period_metrics(rows: list[tuple], avg_processing: float) -> dict:
    requests = sum(r[2] for r in rows)
    exceptions = sum(r[5] for r in rows)
    completed = sum(r[8] for r in rows)
    sla = sum(r[7] for r in rows)
    ftr = sum(r[9] for r in rows)
    return {
        "requests": requests,
        "exception_rate": exceptions / requests,
        "control_pass_rate": 1 - exceptions / requests,
        "sla_met_rate": sla / completed,
        "first_time_right_rate": ftr / requests,
        "avg_processing_hours": avg_processing,
        "open_cases": sum(r[4] for r in rows),
    }

metrics = {
    "baseline": period_metrics(baseline, 21.7),
    "enhanced": period_metrics(enhanced, 15.84),
    "control_exception_events": len(exception_records),
    "technical_tickets": len(ticket_records),
    "data_quality_tests": 12,
}
(PROJECT / "docs/metrics_summary.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

# Create a portable SQLite database with the same public tables.
db_path = PROJECT / "data/synthetic_control_mi.sqlite"
if db_path.exists():
    db_path.unlink()
con = sqlite3.connect(db_path)
try:
    for table_name, rows in [
        ("dim_firm", firms), ("dim_adviser", advisers), ("dim_agency", agencies), ("dim_date", dates),
        ("fact_access_requests", request_records), ("fact_control_exceptions", exception_records),
        ("fact_it_tickets", ticket_records),
    ]:
        columns = list(rows[0].keys())
        con.execute(f'CREATE TABLE "{table_name}" ({", ".join(f"\"{c}\"" for c in columns)})')
        placeholders = ",".join("?" for _ in columns)
        con.executemany(
            f'INSERT INTO "{table_name}" VALUES ({placeholders})',
            [[row[c] for c in columns] for row in rows],
        )
    con.commit()
finally:
    con.close()

print(json.dumps({
    "project": str(PROJECT),
    "requests": len(request_records),
    "exceptions": len(exception_records),
    "tickets": len(ticket_records),
}, indent=2))
