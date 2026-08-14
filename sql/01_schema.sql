PRAGMA foreign_keys = ON;

CREATE TABLE dim_firm (
    firm_id TEXT PRIMARY KEY,
    firm_name TEXT NOT NULL,
    legal_structure TEXT NOT NULL,
    firm_risk_band TEXT NOT NULL,
    region TEXT NOT NULL
);

CREATE TABLE dim_adviser (
    adviser_id TEXT PRIMARY KEY,
    firm_id TEXT NOT NULL,
    authority_role TEXT NOT NULL,
    active_status TEXT NOT NULL,
    FOREIGN KEY (firm_id) REFERENCES dim_firm(firm_id)
);

CREATE TABLE dim_agency (
    agency_id TEXT PRIMARY KEY,
    agency_name TEXT NOT NULL,
    product_line TEXT NOT NULL
);

CREATE TABLE dim_control_rule (
    control_id TEXT PRIMARY KEY,
    control_name TEXT NOT NULL,
    severity TEXT NOT NULL,
    control_objective TEXT NOT NULL
);

CREATE TABLE fact_access_requests (
    request_id TEXT PRIMARY KEY,
    request_date TEXT NOT NULL,
    year_month TEXT NOT NULL,
    process_version TEXT NOT NULL,
    request_type TEXT NOT NULL,
    firm_id TEXT NOT NULL,
    adviser_id TEXT NOT NULL,
    agency_id TEXT NOT NULL,
    product_line TEXT NOT NULL,
    requested_scope TEXT NOT NULL,
    authority_role TEXT NOT NULL,
    verification_method TEXT NOT NULL,
    evidence_status TEXT NOT NULL,
    outcome TEXT NOT NULL,
    approved_flag INTEGER NOT NULL,
    open_case_flag INTEGER NOT NULL,
    has_control_exception INTEGER NOT NULL,
    high_exception_count INTEGER NOT NULL,
    sla_met_flag INTEGER NOT NULL,
    completed_flag INTEGER NOT NULL,
    first_time_right_flag INTEGER NOT NULL,
    processing_hours REAL NOT NULL,
    FOREIGN KEY (firm_id) REFERENCES dim_firm(firm_id),
    FOREIGN KEY (adviser_id) REFERENCES dim_adviser(adviser_id),
    FOREIGN KEY (agency_id) REFERENCES dim_agency(agency_id)
);

CREATE TABLE fact_control_exceptions (
    exception_id TEXT PRIMARY KEY,
    request_id TEXT NOT NULL,
    control_id TEXT NOT NULL,
    severity TEXT NOT NULL,
    detected_date TEXT NOT NULL,
    remediation_status TEXT NOT NULL,
    remediation_hours REAL NOT NULL,
    FOREIGN KEY (request_id) REFERENCES fact_access_requests(request_id),
    FOREIGN KEY (control_id) REFERENCES dim_control_rule(control_id)
);

CREATE TABLE fact_it_tickets (
    ticket_id TEXT PRIMARY KEY,
    request_id TEXT NOT NULL,
    created_date TEXT NOT NULL,
    ticket_status TEXT NOT NULL,
    ticket_age_hours REAL NOT NULL,
    ticket_sla_met_flag INTEGER NOT NULL,
    FOREIGN KEY (request_id) REFERENCES fact_access_requests(request_id)
);

