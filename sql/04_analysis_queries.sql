-- Baseline versus enhanced headline measures.
SELECT
    process_version,
    COUNT(*) AS requests,
    ROUND(100.0 * SUM(has_control_exception) / COUNT(*), 1) AS exception_rate_pct,
    ROUND(100.0 * (COUNT(*) - SUM(has_control_exception)) / COUNT(*), 1) AS control_pass_rate_pct,
    ROUND(100.0 * SUM(sla_met_flag) / SUM(completed_flag), 1) AS sla_met_rate_pct,
    ROUND(100.0 * SUM(first_time_right_flag) / COUNT(*), 1) AS first_time_right_pct,
    ROUND(AVG(processing_hours), 1) AS avg_processing_hours
FROM fact_access_requests
GROUP BY process_version;

-- Prioritised open control workload.
SELECT c.severity, c.control_name, COUNT(*) AS open_events
FROM fact_control_exceptions e
JOIN dim_control_rule c ON c.control_id=e.control_id
WHERE e.remediation_status='Open'
GROUP BY c.severity, c.control_name
ORDER BY CASE c.severity WHEN 'High' THEN 1 ELSE 2 END, open_events DESC;

-- Segmentation for investigation, not fraud inference.
SELECT product_line, request_type, requested_scope,
       COUNT(*) AS requests,
       SUM(has_control_exception) AS exception_requests,
       ROUND(100.0 * SUM(has_control_exception) / COUNT(*), 1) AS exception_rate_pct
FROM fact_access_requests
GROUP BY product_line, request_type, requested_scope
ORDER BY exception_rate_pct DESC;

