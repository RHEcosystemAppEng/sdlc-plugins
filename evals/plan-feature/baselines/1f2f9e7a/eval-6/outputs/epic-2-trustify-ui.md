Issue type: Epic (hierarchyLevel 1)
Summary: TC-9006: trustify-ui
Parent: TC-9006
additional_fields: {"labels": ["ai-generated-jira"], "priority": {"name": "Major"}, "fixVersions": [{"name": "RHTPA 1.5.0"}]}

Description (plain text):

Frontend work for TC-9006 (vulnerability remediation tracking dashboard) in trustify-ui. Adds typed API client functions, models, React Query hooks and MSW mocks for the new remediation endpoints, a new /remediation dashboard page with summary cards (Open, In Progress, Resolved) and a 30-day remediation progress chart, and a filterable, sortable table of outstanding vulnerabilities (filters: severity, product, status). Depends on the trustify-backend Epic endpoints.

Tasks: Task 5 (API client, hooks, mocks), Task 6 (dashboard page, cards, chart, route), Task 7 (filterable vulnerability table).
