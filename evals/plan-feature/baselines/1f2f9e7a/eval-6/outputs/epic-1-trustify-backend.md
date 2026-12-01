Issue type: Epic (hierarchyLevel 1)
Summary: TC-9006: trustify-backend
Parent: TC-9006
additional_fields: {"labels": ["ai-generated-jira"], "priority": {"name": "Major"}, "fixVersions": [{"name": "RHTPA 1.5.0"}]}

Description (plain text):

Backend work for TC-9006 (vulnerability remediation tracking dashboard) in trustify-backend. Adds a new remediation module under modules/fundamental exposing read-only aggregation endpoints computed from existing SBOM, advisory and SBOM-advisory correlation data (no new database tables): GET /api/v2/remediation/summary (counts by severity and status), GET /api/v2/remediation/by-product (paginated per-product breakdown), GET /api/v2/remediation/vulnerabilities (filterable, sortable list for the dashboard table) and GET /api/v2/remediation/trend (daily status counts for the past 30 days), plus integration tests and documentation of the dashboard and endpoints.

Tasks: Task 1 (summary endpoint + module), Task 2 (by-product endpoint), Task 3 (vulnerabilities list endpoint), Task 4 (trend endpoint), Task 8 (documentation).
