CREATE VIEW vw_request_control_mi AS
SELECT
    r.request_id,
    r.year_month,
    r.process_version,
    r.request_type,
    r.product_line,
    r.requested_scope,
    r.firm_id,
    f.firm_risk_band,
    r.approved_flag,
    r.open_case_flag,
    r.has_control_exception,
    r.high_exception_count,
    r.sla_met_flag,
    r.completed_flag,
    r.first_time_right_flag,
    r.processing_hours
FROM fact_access_requests r
JOIN dim_firm f ON f.firm_id = r.firm_id;

CREATE VIEW vw_monthly_kpi AS
SELECT
    year_month,
    process_version,
    COUNT(DISTINCT request_id) AS total_requests,
    SUM(approved_flag) AS approved_requests,
    SUM(open_case_flag) AS open_cases,
    SUM(has_control_exception) AS exception_requests,
    SUM(sla_met_flag) AS sla_met_requests,
    SUM(completed_flag) AS completed_requests,
    SUM(first_time_right_flag) AS first_time_right_requests,
    ROUND(AVG(processing_hours), 2) AS avg_processing_hours,
    1.0 * SUM(has_control_exception) / COUNT(DISTINCT request_id) AS exception_rate,
    1.0 * SUM(sla_met_flag) / NULLIF(SUM(completed_flag), 0) AS sla_met_rate
FROM fact_access_requests
GROUP BY year_month, process_version;

CREATE VIEW vw_control_exception_workload AS
SELECT
    e.control_id,
    c.control_name,
    c.severity,
    COUNT(*) AS exception_events,
    SUM(CASE WHEN e.remediation_status = 'Open' THEN 1 ELSE 0 END) AS open_exceptions,
    ROUND(AVG(e.remediation_hours), 2) AS avg_remediation_hours
FROM fact_control_exceptions e
JOIN dim_control_rule c ON c.control_id = e.control_id
GROUP BY e.control_id, c.control_name, c.severity;

