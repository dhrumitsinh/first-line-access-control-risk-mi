-- Each statement should return zero rows or the documented expected value.
SELECT request_id, COUNT(*) FROM fact_access_requests GROUP BY request_id HAVING COUNT(*) > 1;
SELECT * FROM fact_access_requests WHERE request_id IS NULL OR request_date IS NULL;
SELECT r.* FROM fact_access_requests r LEFT JOIN dim_firm f ON f.firm_id=r.firm_id WHERE f.firm_id IS NULL;
SELECT r.* FROM fact_access_requests r LEFT JOIN dim_adviser a ON a.adviser_id=r.adviser_id WHERE a.adviser_id IS NULL;
SELECT r.* FROM fact_access_requests r LEFT JOIN dim_agency a ON a.agency_id=r.agency_id WHERE a.agency_id IS NULL;
SELECT e.* FROM fact_control_exceptions e LEFT JOIN fact_access_requests r ON r.request_id=e.request_id WHERE r.request_id IS NULL;
SELECT e.* FROM fact_control_exceptions e LEFT JOIN dim_control_rule c ON c.control_id=e.control_id WHERE c.control_id IS NULL;
SELECT t.* FROM fact_it_tickets t LEFT JOIN fact_access_requests r ON r.request_id=t.request_id WHERE r.request_id IS NULL;
SELECT * FROM fact_access_requests WHERE sla_met_flag=1 AND completed_flag=0;
SELECT * FROM fact_access_requests WHERE open_case_flag + completed_flag <> 1;
SELECT COUNT(*) AS expected_50000 FROM fact_access_requests;
SELECT COUNT(*) AS expected_17406 FROM fact_control_exceptions;

