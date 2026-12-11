#!/usr/bin/env python3
"""JIRA REST API v3 client with markdown-to-ADF conversion.

This client provides a fallback mechanism for sdlc-workflow skills when
Atlassian MCP is unavailable due to organizational policies.

Uses only Python stdlib - no external dependencies required.
"""

import json
import os
import re
import socket
import sys
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from base64 import b64encode
from typing import Dict, List, Optional, Any

# The runner<->Atlassian-gateway path silently drops SYNs under burst load
# (TC-8068); urlopen without a timeout then hangs forever, and one dropped
# connection fails the whole pre-script. Cap connect/read at 30s and retry
# connection-level failures with bounded linear backoff. HTTP errors
# (4xx/5xx) propagate unchanged and are never retried.
CONNECT_TIMEOUT_SECONDS = 30
CONNECT_ATTEMPTS = 5
CONNECT_BACKOFF_SECONDS = 2

socket.setdefaulttimeout(CONNECT_TIMEOUT_SECONDS)

# Methods that are safe to retry: HTTP semantics (GET/HEAD/PUT/DELETE).
# POST is only retried when it is read-only (search/jql); write POSTs are
# not retried after connection failures, since Jira may have processed the
# request before the response was lost and retrying would duplicate the
# action (create_issue, add_comment, transition, issueLink).
IDEMPOTENT_METHODS = {"GET", "HEAD", "PUT", "DELETE"}
READ_ONLY_POST_ENDPOINTS = ("search/jql",)


def _is_retryable(method: str, endpoint: str) -> bool:
    if method in IDEMPOTENT_METHODS:
        return True
    return method == "POST" and any(endpoint.startswith(prefix) for prefix in READ_ONLY_POST_ENDPOINTS)


def _read_with_retry(request) -> str:
    """Open and read the full body, retrying connection-level failures.

    Keeps the body read inside the retry loop so a connection that stalls or
    drops mid-response is retried as a transient connection failure rather
    than escaping as an unhandled error. HTTPError (any status) is raised
    immediately without retrying.
    """
    for attempt in range(CONNECT_ATTEMPTS):
        try:
            with urlopen(request) as response:
                return response.read().decode('utf-8')
        except HTTPError:
            raise
        except (URLError, TimeoutError, ConnectionError) as error:
            if attempt == CONNECT_ATTEMPTS - 1:
                raise
            wait = CONNECT_BACKOFF_SECONDS * (attempt + 1)
            reason = getattr(error, 'reason', error)
            print(f"[retry] connection attempt {attempt + 1} failed ({reason}); retrying in {wait}s", file=sys.stderr)
            time.sleep(wait)


def get_credentials() -> tuple[str, Optional[str], str]:
    """Read credentials from environment variables.

    ``JIRA_EMAIL`` is optional: when set, requests use Basic auth (personal API
    tokens, which are Basic-only); when unset, requests send the token as a
    Bearer header (Atlassian Service Account tokens on the API gateway).

    Returns:
        Tuple of (server_url, email or None, api_token)

    Raises:
        SystemExit: If JIRA_SERVER_URL or JIRA_API_TOKEN is missing
    """
    server_url = os.getenv('JIRA_SERVER_URL')
    email = os.getenv('JIRA_EMAIL') or None
    api_token = os.getenv('JIRA_API_TOKEN')

    if not all([server_url, api_token]):
        missing = []
        if not server_url:
            missing.append('JIRA_SERVER_URL')
        if not api_token:
            missing.append('JIRA_API_TOKEN')

        print(f"❌ Missing credentials: {', '.join(missing)}", file=sys.stderr)
        print("Set these environment variables before running this command.", file=sys.stderr)
        sys.exit(1)

    return server_url.rstrip('/'), email, api_token


def build_auth_header(email: Optional[str], api_token: str) -> str:
    """Build the Authorization header value: Basic when an email is set, else Bearer.

    Args:
        email: Account email for Basic auth, or None to send a Bearer token
        api_token: The Jira API token

    Returns:
        The ``Authorization`` header value
    """
    if email:
        auth_b64 = b64encode(f"{email}:{api_token}".encode('utf-8')).decode('ascii')
        return f"Basic {auth_b64}"
    return f"Bearer {api_token}"


def mask_token(token: str) -> str:
    """Mask API token for safe logging.

    Args:
        token: The API token to mask

    Returns:
        Masked token showing first 8 and last 4 characters
    """
    if len(token) <= 12:
        return "***"
    return f"{token[:8]}...{token[-4:]}"


def make_request(method: str, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
    """Make authenticated JIRA API request.

    Args:
        method: HTTP method (GET, POST, PUT, DELETE)
        endpoint: API endpoint relative to /rest/api/3/
        data: Optional request body (will be JSON-encoded)

    Returns:
        Parsed JSON response

    Raises:
        SystemExit: On HTTP errors or connection failures
    """
    server_url, email, api_token = get_credentials()

    # Build request
    url = f"{server_url}/rest/api/3/{endpoint}"

    headers = {
        'Authorization': build_auth_header(email, api_token),
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    }

    request = Request(url, headers=headers, method=method)
    if data:
        request.data = json.dumps(data).encode('utf-8')

    # Execute with error handling
    try:
        if _is_retryable(method, endpoint):
            response_data = _read_with_retry(request)
        else:
            with urlopen(request) as response:
                response_data = response.read().decode('utf-8')
        if response_data:
            return json.loads(response_data)
        return {}
    except HTTPError as e:
        handle_http_error(e)
        sys.exit(1)
    except URLError as e:
        print(f"❌ Connection error: {e.reason}", file=sys.stderr)
        print(f"Check that {server_url} is accessible.", file=sys.stderr)
        sys.exit(1)


def handle_http_error(error: HTTPError) -> None:
    """Map HTTP errors to user-friendly messages.

    Args:
        error: The HTTP error to handle
    """
    status = error.code

    if status == 401:
        print("❌ Authentication failed (401 Unauthorized)", file=sys.stderr)
        print("Check your API token (and JIRA_EMAIL, if set). Run /setup to update credentials.", file=sys.stderr)
    elif status == 403:
        print("❌ Permission denied (403 Forbidden)", file=sys.stderr)
        print("Contact your JIRA admin to grant project access.", file=sys.stderr)
    elif status == 404:
        print("❌ Resource not found (404 Not Found)", file=sys.stderr)
        print("Verify the issue key or endpoint path.", file=sys.stderr)
    elif status == 400:
        try:
            error_body = error.read().decode('utf-8')
            error_detail = json.loads(error_body)
            messages = error_detail.get('errorMessages', [])
            errors = error_detail.get('errors', {})

            print("❌ Invalid request (400 Bad Request)", file=sys.stderr)
            if messages:
                for msg in messages:
                    print(f"  • {msg}", file=sys.stderr)
            if errors:
                for field, msg in errors.items():
                    print(f"  • {field}: {msg}", file=sys.stderr)
        except:
            print("❌ Invalid request format (400 Bad Request)", file=sys.stderr)
    else:
        print(f"❌ HTTP {status}: {error.reason}", file=sys.stderr)


def markdown_to_adf(md_text: str) -> Dict[str, Any]:
    """Convert markdown to Atlassian Document Format.

    Supports:
    - Headings (# and ##)
    - Paragraphs
    - Bullet lists (-)
    - Ordered lists (1. 2. etc.)
    - Bold (**text**)
    - Italic (*text*)
    - Inline code (`code`)
    - Code blocks (```language)
    - Links ([text](url))
    - Horizontal rules (---)

    Args:
        md_text: Markdown text to convert

    Returns:
        ADF document structure
    """
    doc = {"type": "doc", "version": 1, "content": []}

    # Process line by line to handle fenced code blocks with blank lines
    lines = md_text.split('\n')
    i = 0
    in_code_block = False
    code_block_lines = []
    code_language = 'text'
    current_block_lines = []

    def flush_current_block():
        """Process accumulated non-code block lines."""
        if not current_block_lines:
            return

        block = '\n'.join(current_block_lines).strip()
        current_block_lines.clear()

        if not block:
            return

        # Horizontal rule
        if re.match(r'^-{3,}$', block):
            doc["content"].append({"type": "rule"})
            return

        # Heading level 1
        if block.startswith('# ') and not block.startswith('## '):
            doc["content"].append({
                "type": "heading",
                "attrs": {"level": 1},
                "content": parse_inline_formatting(block[2:])
            })
            return

        # Heading level 2 - render as bold paragraph for task descriptions
        if block.startswith('## '):
            # Split on first newline to separate header from any following content
            lines = block.split('\n', 1)
            header_text = lines[0][3:]  # Remove '## '

            # Create bold paragraph for header
            header_content = parse_inline_formatting(header_text)
            for node in header_content:
                if node.get("type") == "text":
                    node["marks"] = node.get("marks", []) + [{"type": "strong"}]
            doc["content"].append({
                "type": "paragraph",
                "content": header_content
            })

            # If there's content after the header on following lines, process it as regular paragraph
            if len(lines) > 1 and lines[1].strip():
                doc["content"].append({
                    "type": "paragraph",
                    "content": parse_inline_formatting(lines[1])
                })
            return

        # Bullet list
        if re.match(r'^[-*]\s', block):
            items = []
            for line in block.split('\n'):
                if re.match(r'^[-*]\s', line):
                    text = re.sub(r'^[-*]\s+', '', line)
                    items.append({
                        "type": "listItem",
                        "content": [{
                            "type": "paragraph",
                            "content": parse_inline_formatting(text)
                        }]
                    })
            doc["content"].append({"type": "bulletList", "content": items})
            return

        # Ordered list
        if re.match(r'^\d+\.\s', block):
            items = []
            for line in block.split('\n'):
                if re.match(r'^\d+\.\s', line):
                    text = re.sub(r'^\d+\.\s+', '', line)
                    items.append({
                        "type": "listItem",
                        "content": [{
                            "type": "paragraph",
                            "content": parse_inline_formatting(text)
                        }]
                    })
            doc["content"].append({"type": "orderedList", "content": items})
            return

        # Regular paragraph
        doc["content"].append({
            "type": "paragraph",
            "content": parse_inline_formatting(block)
        })

    while i < len(lines):
        line = lines[i]

        # Check for code block start
        code_start_match = re.match(r'^```(\w+)?$', line)
        if code_start_match and not in_code_block:
            # Flush any accumulated non-code lines
            flush_current_block()

            in_code_block = True
            code_language = code_start_match.group(1) or 'text'
            code_block_lines = []
            i += 1
            continue

        # Check for code block end
        if line.strip() == '```' and in_code_block:
            # End of code block
            code = '\n'.join(code_block_lines)
            doc["content"].append({
                "type": "codeBlock",
                "attrs": {"language": code_language},
                "content": [{"type": "text", "text": code}]
            })
            in_code_block = False
            code_block_lines = []
            i += 1
            continue

        # Inside code block - accumulate all lines
        if in_code_block:
            code_block_lines.append(line)
            i += 1
            continue

        # Outside code block - accumulate lines for block processing
        # Empty line signals potential block boundary
        if not line.strip():
            flush_current_block()
            i += 1
            continue

        # Non-empty line - add to current block
        current_block_lines.append(line)
        i += 1

    # Flush any remaining block
    flush_current_block()

    return doc


def parse_inline_formatting(text: str) -> List[Dict[str, Any]]:
    """Parse inline formatting (bold, italic, code, links) into ADF nodes.

    Args:
        text: Text with inline markdown formatting

    Returns:
        List of ADF text nodes with marks
    """
    nodes = []

    # Simple implementation: handle bold, italic, code, links
    # Pattern: **bold** or *italic* or `code` or [text](url)
    pos = 0

    while pos < len(text):
        # Try to match formatting patterns

        # Bold: **text**
        bold_match = re.match(r'\*\*(.+?)\*\*', text[pos:])
        if bold_match:
            nodes.append({
                "type": "text",
                "text": bold_match.group(1),
                "marks": [{"type": "strong"}]
            })
            pos += len(bold_match.group(0))
            continue

        # Italic: *text*
        italic_match = re.match(r'\*(.+?)\*', text[pos:])
        if italic_match:
            nodes.append({
                "type": "text",
                "text": italic_match.group(1),
                "marks": [{"type": "em"}]
            })
            pos += len(italic_match.group(0))
            continue

        # Inline code: `code`
        code_match = re.match(r'`(.+?)`', text[pos:])
        if code_match:
            nodes.append({
                "type": "text",
                "text": code_match.group(1),
                "marks": [{"type": "code"}]
            })
            pos += len(code_match.group(0))
            continue

        # Link: [text](url)
        link_match = re.match(r'\[(.+?)\]\((.+?)\)', text[pos:])
        if link_match:
            nodes.append({
                "type": "text",
                "text": link_match.group(1),
                "marks": [{"type": "link", "attrs": {"href": link_match.group(2)}}]
            })
            pos += len(link_match.group(0))
            continue

        # Plain text: accumulate until next formatting char
        plain_match = re.match(r'[^\*`\[]+', text[pos:])
        if plain_match:
            nodes.append({
                "type": "text",
                "text": plain_match.group(0)
            })
            pos += len(plain_match.group(0))
            continue

        # Single character that didn't match (edge case)
        nodes.append({"type": "text", "text": text[pos]})
        pos += 1

    return nodes if nodes else [{"type": "text", "text": text}]


def sanitize_adf(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Sanitize ADF by converting taskList/taskItem nodes to bulletList/listItem.

    The Jira ADF spec requires a localId attribute on taskList and taskItem nodes,
    but LLMs frequently omit it. Converting to bulletList/listItem avoids the
    requirement entirely and prevents 400 INVALID_INPUT errors.

    Args:
        doc: ADF document to sanitize

    Returns:
        Sanitized ADF document (modified in place and returned)
    """
    def walk(node: Dict[str, Any]) -> None:
        if node.get("type") == "taskList":
            node["type"] = "bulletList"
            node.pop("attrs", None)
        elif node.get("type") == "taskItem":
            node["type"] = "listItem"
            node.pop("attrs", None)

        for child in node.get("content", []):
            if isinstance(child, dict):
                walk(child)

    walk(doc)
    return doc


# =============================================================================
# JIRA API Operations
# =============================================================================

def get_issue(issue_key: str, fields: str = "*all") -> Dict[str, Any]:
    """Get JIRA issue by key.

    Args:
        issue_key: Issue key (e.g., TC-123)
        fields: Comma-separated field names or "*all" for all fields

    Returns:
        Issue object with requested fields
    """
    return make_request('GET', f"issue/{issue_key}?fields={fields}")


def create_issue(
    project_key: str,
    summary: str,
    description_md: Optional[str] = None,
    issue_type: str = "",
    labels: Optional[List[str]] = None,
    assignee_id: Optional[str] = None,
    priority: Optional[str] = None,
    fix_versions: Optional[List[str]] = None,
    custom_fields: Optional[Dict[str, Any]] = None,
    description_adf: Optional[Dict[str, Any]] = None,
    parent: Optional[str] = None,
    security: Optional[Any] = None
) -> Dict[str, Any]:
    """Create JIRA issue with a markdown or pre-rendered ADF description.

    Args:
        project_key: Project key (e.g., TC)
        summary: Issue summary/title
        description_md: Issue description in markdown (auto-converted to ADF)
        issue_type: Issue type ID or name
        labels: Optional list of labels
        assignee_id: Optional assignee account ID
        priority: Optional priority name (e.g., "Major")
        fix_versions: Optional list of fixVersion names
        custom_fields: Optional custom field values (field_id: value)
        description_adf: Pre-rendered ADF description (takes precedence over description_md)
        parent: Optional parent issue key (creates a sub-task under it)
        security: Optional Jira issue security level — a level id (e.g., "10034")
            or an object carrying one (e.g., ``{"id": "10034", "name": "Red Hat Employee"}``).
            Serialized as ``fields.security``; omitted when not supplied.

    Returns:
        Created issue object with key and ID
    """
    # Fail fast on a missing issue type: an empty (or whitespace-only) value would
    # otherwise serialize to {"name": ""} below and surface as an opaque Jira 400
    # instead of a clear programming error at the call site.
    if not issue_type or not issue_type.strip():
        print(
            "❌ Missing issue type: create_issue requires a non-empty issue_type",
            file=sys.stderr,
        )
        print(
            "Pass an issue type ID (e.g., 10001) or name (e.g., Task, Sub-task).",
            file=sys.stderr,
        )
        sys.exit(1)

    # Prefer a pre-rendered ADF description; fall back to converting markdown,
    # then to an empty document when neither is supplied.
    if description_adf is not None:
        description = description_adf
    elif description_md is not None:
        description = markdown_to_adf(description_md)
    else:
        description = {"type": "doc", "version": 1, "content": []}

    data = {
        "fields": {
            "project": {"key": project_key},
            "summary": summary,
            "description": sanitize_adf(description),
            "issuetype": {"id": issue_type} if issue_type.isdigit() else {"name": issue_type},
        }
    }

    if parent:
        data["fields"]["parent"] = {"key": parent}

    if labels:
        data["fields"]["labels"] = labels

    if assignee_id:
        data["fields"]["assignee"] = {"id": assignee_id}

    if priority:
        data["fields"]["priority"] = {"name": priority}

    if fix_versions:
        data["fields"]["fixVersions"] = [{"name": v} for v in fix_versions if v]

    if security is not None:
        # Fail fast: Jira silently applies no security level to issue types whose
        # security field is optional, so a malformed value must never degrade to
        # an omitted key and leave the issue unprotected.
        level_id = security.get("id") if isinstance(security, dict) else security
        if (isinstance(level_id, bool) or not isinstance(level_id, (str, int))
                or not str(level_id).strip()):
            print(
                "❌ Invalid security level: create_issue requires a level id or an object with an id",
                file=sys.stderr,
            )
            sys.exit(1)
        data["fields"]["security"] = {"id": str(level_id)}

    if custom_fields:
        # Fail fast: a generic merge runs after the validated security write, so a
        # ``security`` key here would silently replace or null the inherited level
        # and create an unprotected issue. The validated argument is authoritative.
        if security is not None and 'security' in custom_fields:
            print(
                "❌ Conflicting security level: create_issue received both security "
                "and custom_fields['security']",
                file=sys.stderr,
            )
            print(
                "Pass the level only through the security argument so the validated "
                "value cannot be overridden.",
                file=sys.stderr,
            )
            sys.exit(1)
        data["fields"].update(custom_fields)

    return make_request('POST', 'issue', data)


def update_issue(
    issue_key: str,
    fields: Dict[str, Any]
) -> None:
    """Update JIRA issue fields.

    Args:
        issue_key: Issue key (e.g., TC-123)
        fields: Field updates as dict (field_name: value)
    """
    data = {"fields": fields}
    make_request('PUT', f"issue/{issue_key}", data)


def add_comment(issue_key: str, comment_md: str) -> Dict[str, Any]:
    """Add comment to JIRA issue.

    Args:
        issue_key: Issue key (e.g., TC-123)
        comment_md: Comment text in markdown (auto-converted to ADF)

    Returns:
        Created comment object
    """
    data = {"body": sanitize_adf(markdown_to_adf(comment_md))}
    return make_request('POST', f"issue/{issue_key}/comment", data)


def transition_issue(issue_key: str, transition_id: str) -> None:
    """Transition JIRA issue to a new status.

    Args:
        issue_key: Issue key (e.g., TC-123)
        transition_id: Transition ID from get_transitions()
    """
    data = {"transition": {"id": transition_id}}
    make_request('POST', f"issue/{issue_key}/transitions", data)


def get_transitions(issue_key: str) -> List[Dict[str, Any]]:
    """Get available transitions for an issue.

    Args:
        issue_key: Issue key (e.g., TC-123)

    Returns:
        List of available transitions with IDs and names
    """
    result = make_request('GET', f"issue/{issue_key}/transitions")
    return result.get('transitions', [])


def search_jql(
    jql: str,
    fields: Optional[str] = None,
    max_results: int = 50,
    next_page_token: Optional[str] = None
) -> Dict[str, Any]:
    """Search JIRA issues using JQL.

    Uses the enhanced search endpoint ``POST /rest/api/3/search/jql``. The legacy
    ``/rest/api/3/search`` endpoint was removed by Atlassian and now returns
    HTTP 410 Gone. The enhanced endpoint drops the ``total`` field and replaces
    the ``startAt`` offset with opaque ``nextPageToken`` cursor pagination.

    POST (JSON body) is used rather than GET so ``fields`` is sent as a proper
    JSON array. The GET variant takes ``fields`` as a comma-separated query
    value, and URL-encoding the commas (``%2C``) can make the endpoint treat the
    whole list as one unknown field name — the issues come back without the
    requested custom fields, which silently breaks callers that read them.

    Args:
        jql: JQL query string
        fields: Comma-separated field names (default: summary,status,assignee)
        max_results: Maximum results per page (max 50)
        next_page_token: Opaque cursor from a prior response's ``nextPageToken``
            (omit for the first page)

    Returns:
        Search results with an ``issues`` array; ``nextPageToken`` is present
        when more pages remain (``isLast`` is false)
    """
    if fields is None:
        fields = "summary,status,assignee,priority,issuetype,labels"

    body: Dict[str, Any] = {
        "jql": jql,
        "fields": [f.strip() for f in fields.split(",") if f.strip()],
        "maxResults": max_results,
    }
    if next_page_token:
        body["nextPageToken"] = next_page_token
    return make_request('POST', 'search/jql', body)


def search_jql_all(
    jql: str,
    fields: Optional[str] = None,
    page_size: int = 50,
    max_pages: int = 200,
) -> Dict[str, Any]:
    """Search JIRA issues using JQL, following ``nextPageToken`` across all pages.

    ``search_jql`` returns a single page (at most 50 issues) and an opaque
    ``nextPageToken`` when more remain, so a single-page call silently drops any
    match beyond the first page. A broad ``~`` recall on the Git Pull Request
    custom field can exceed one page, which would make ``resolve_gated_issue``
    miss an exact PR match and emit a false ADR-0072 skip. This helper follows
    the cursor to the last page and returns one response whose ``issues`` array
    holds every matched issue, so an exact-match verifier sees the full set.

    Args:
        jql: JQL query string
        fields: Comma-separated field names (default matches ``search_jql``)
        page_size: Results per page (the endpoint caps this at 50 server-side)
        max_pages: Safety bound on pages fetched, to avoid an unbounded loop if
            the server keeps returning a cursor

    Returns:
        A search-response-shaped dict with the aggregated ``issues`` array and
        ``isLast`` true (``nextPageToken`` omitted).

    Raises:
        SystemExit: propagated from ``make_request`` on any Jira/HTTP error, or
            raised here (exit 1) if ``max_pages`` is exhausted while the server
            still offers a cursor — failing loud rather than returning a
            possibly-truncated result set (CONVENTIONS.md §Error Handling).
    """
    all_issues: List[Dict[str, Any]] = []
    token: Optional[str] = None
    for _ in range(max_pages):
        page = search_jql(
            jql, fields=fields, max_results=page_size, next_page_token=token
        )
        all_issues.extend(page.get("issues", []))
        token = page.get("nextPageToken")
        if not token:
            return {"issues": all_issues, "isLast": True}

    print(
        f"❌ search_jql_all: exceeded max_pages={max_pages} while paginating; "
        "refusing to return a possibly-truncated result set",
        file=sys.stderr,
    )
    sys.exit(1)


def create_link(
    inward_issue: str,
    outward_issue: str,
    link_type: str
) -> None:
    """Create link between two JIRA issues.

    Args:
        inward_issue: Inward issue key (e.g., TC-123)
        outward_issue: Outward issue key (e.g., TC-456)
        link_type: Link type name (e.g., "Blocks", "Relates", "Depend", "Incorporates")
    """
    data = {
        "type": {"name": link_type},
        "inwardIssue": {"key": inward_issue},
        "outwardIssue": {"key": outward_issue}
    }
    make_request('POST', 'issueLink', data)


def get_user_info() -> Dict[str, Any]:
    """Get current user information.

    Returns:
        User object with accountId, displayName, emailAddress
    """
    return make_request('GET', 'myself')


def verify_identity() -> Dict[str, Any]:
    """Confirm the configured credential resolves to a real Jira principal.

    Some invalid credentials (e.g. a Service Account token used outside the API
    gateway) make JQL searches return an empty result instead of an HTTP error,
    which is indistinguishable from a genuine no-match. Callers that treat an
    empty search as meaningful must call this first.

    Returns:
        The ``myself`` user object (contains a non-empty ``accountId``)

    Raises:
        SystemExit: On HTTP errors (401/403 via make_request), or if the
            response carries no ``accountId`` (anonymous / unresolved principal)
    """
    user = get_user_info()
    account_id = user.get('accountId') if isinstance(user, dict) else None
    if not isinstance(account_id, str) or not account_id:
        print("❌ Jira identity could not be verified: /myself returned no accountId "
              "(unauthenticated or unresolved principal)", file=sys.stderr)
        sys.exit(1)
    return user


def verify_project_access(project_key: str) -> Dict[str, Any]:
    """Confirm the credential can browse ``project_key``.

    Jira silently drops issues the caller cannot see, so a search by an account
    without Browse Projects returns an empty result instead of an error. Callers
    that treat an empty search as meaningful must call this first.

    Args:
        project_key: Project key (e.g., TC)

    Returns:
        The ``mypermissions`` response

    Raises:
        SystemExit: On HTTP errors, or unless BROWSE_PROJECTS.havePermission is true
    """
    query = urlencode({'projectKey': project_key, 'permissions': 'BROWSE_PROJECTS'})
    result = make_request('GET', f"mypermissions?{query}")
    permissions = result.get('permissions') if isinstance(result, dict) else None
    browse = permissions.get('BROWSE_PROJECTS') if isinstance(permissions, dict) else None
    if not isinstance(browse, dict) or browse.get('havePermission') is not True:
        print(f"❌ The Jira credential cannot browse project {project_key} "
              "(BROWSE_PROJECTS not granted); searches would silently return no issues",
              file=sys.stderr)
        sys.exit(1)
    return result


# Process-wide cache for get_server_info(); serverInfo does not change mid-run.
_SERVER_INFO_CACHE: Optional[Dict[str, Any]] = None


def get_server_info() -> Dict[str, Any]:
    """Get Jira server info, fetched once per process and cached.

    ``baseUrl`` is the site address (e.g. ``https://redhat.atlassian.net``)
    whether JIRA_SERVER_URL is the site or the API gateway, so it is the base
    for human-facing ``/browse/`` links.

    Returns:
        serverInfo object with baseUrl, version, deploymentType

    Raises:
        SystemExit: On HTTP errors, or if the response has no ``baseUrl``
    """
    global _SERVER_INFO_CACHE
    if _SERVER_INFO_CACHE is None:
        info = make_request('GET', 'serverInfo')
        base_url = info.get('baseUrl') if isinstance(info, dict) else None
        if not isinstance(base_url, str) or not base_url:
            print("❌ serverInfo response has no baseUrl; cannot build Jira browse links", file=sys.stderr)
            sys.exit(1)
        _SERVER_INFO_CACHE = info
    return _SERVER_INFO_CACHE


def browse_url(issue_key: str) -> str:
    """Build the human-facing ``/browse/`` URL for an issue from serverInfo.baseUrl.

    Args:
        issue_key: Issue key (e.g., TC-123)

    Returns:
        ``<site baseUrl>/browse/<issue_key>``
    """
    return f"{get_server_info()['baseUrl'].rstrip('/')}/browse/{issue_key}"


def get_remote_links(issue_key: str, strict: bool = False) -> Any:
    """Get remote links for a JIRA issue.

    Args:
        issue_key: Issue key (e.g., TC-123)
        strict: Return the endpoint's raw payload without the legacy falsey-to-[]
            coercion. Callers that must tell a real empty array apart from an
            empty body or a JSON null use this to fail closed.

    Returns:
        List of remote link objects, or the raw payload when strict is set.
    """
    result = make_request('GET', f"issue/{issue_key}/remotelink")
    if strict:
        return result
    if isinstance(result, list):
        return result
    if not result:
        return []
    if not isinstance(result, dict):
        raise ValueError(f"Unexpected response type from remotelink API: {type(result).__name__}")
    return result.get('remoteLinks', [result])


def get_project_metadata(project_key: str) -> Dict[str, Any]:
    """Get project metadata including issue types and fields.

    Args:
        project_key: Project key (e.g., TC)

    Returns:
        Project object with issueTypes, components, versions
    """
    return make_request('GET', f"project/{project_key}")


def get_priorities() -> List[Dict[str, Any]]:
    """Get available priority levels.

    Returns:
        List of priority objects with id, name, description, and iconUrl
    """
    return make_request('GET', 'priority')


def get_versions(project_key: str, unreleased_only: bool = False) -> List[Dict[str, Any]]:
    """Get project fixVersions.

    Args:
        project_key: Project key (e.g., TC)
        unreleased_only: If True, filter to non-released, non-archived versions

    Returns:
        List of version objects with id, name, released, archived, releaseDate
    """
    versions = make_request('GET', f"project/{project_key}/versions")
    if unreleased_only:
        versions = [v for v in versions if not v.get('released') and not v.get('archived')]
    return versions


# =============================================================================
# CLI Interface
# =============================================================================

def main(argv=None):
    """CLI entry point with subcommand dispatch.

    Args:
        argv: Command-line arguments (defaults to sys.argv[1:] if None).
              Accepts list for unit testing without subprocess.

    Returns:
        Exit code (0 for success, non-zero for errors) via sys.exit()
    """
    import argparse

    parser = argparse.ArgumentParser(
        description='JIRA REST API v3 client for sdlc-workflow skills',
        epilog=('Set JIRA_SERVER_URL and JIRA_API_TOKEN environment variables before use. '
                'Set JIRA_EMAIL to use Basic auth (personal API tokens); leave it unset to '
                'send the token as Bearer (Service Account tokens on the API gateway).')
    )
    subparsers = parser.add_subparsers(dest='command', required=True, help='Available commands')

    # get_issue
    get_issue_parser = subparsers.add_parser('get_issue', help='Get issue by key')
    get_issue_parser.add_argument('issue_key', help='Issue key (e.g., TC-123)')
    get_issue_parser.add_argument('--fields', default='*all', help='Comma-separated fields or *all')

    # create_issue
    create_issue_parser = subparsers.add_parser('create_issue', help='Create new issue')
    create_issue_parser.add_argument('--project', required=True, help='Project key')
    create_issue_parser.add_argument('--summary', required=True, help='Issue summary')
    create_issue_parser.add_argument('--description-md', required=True, help='Description in markdown')
    create_issue_parser.add_argument('--issue-type', required=True, help='Issue type ID or name')
    create_issue_parser.add_argument('--labels', help='Comma-separated labels')
    create_issue_parser.add_argument('--assignee-id', help='Assignee account ID')
    create_issue_parser.add_argument('--priority', help='Priority name (e.g., Major)')
    create_issue_parser.add_argument('--fix-versions', help='Comma-separated fixVersion names')
    create_issue_parser.add_argument('--security', help='Issue security level ID (e.g., 10034)')

    # update_issue
    update_issue_parser = subparsers.add_parser('update_issue', help='Update issue fields')
    update_issue_parser.add_argument('issue_key', help='Issue key')
    update_issue_parser.add_argument('--fields-json', required=True, help='Fields as JSON object')

    # add_comment
    add_comment_parser = subparsers.add_parser('add_comment', help='Add comment to issue')
    add_comment_parser.add_argument('issue_key', help='Issue key')
    add_comment_parser.add_argument('--comment-md', required=True, help='Comment in markdown')

    # transition_issue
    transition_parser = subparsers.add_parser('transition_issue', help='Transition issue status')
    transition_parser.add_argument('issue_key', help='Issue key')
    transition_parser.add_argument('--transition-id', required=True, help='Transition ID')

    # get_transitions
    get_transitions_parser = subparsers.add_parser('get_transitions', help='Get available transitions')
    get_transitions_parser.add_argument('issue_key', help='Issue key')

    # search_jql
    search_parser = subparsers.add_parser('search_jql', help='Search issues with JQL')
    search_parser.add_argument('--jql', required=True, help='JQL query string')
    search_parser.add_argument('--fields', help='Comma-separated fields')
    search_parser.add_argument('--max-results', type=int, default=50, help='Max results per page (default: 50, endpoint cap)')
    search_parser.add_argument('--next-page-token', help='Opaque cursor from a prior response nextPageToken (single-page pagination)')
    search_parser.add_argument('--all', action='store_true',
                               help='Follow nextPageToken and return every matching issue (ignores --next-page-token)')

    # create_link
    link_parser = subparsers.add_parser('create_link', help='Create issue link')
    link_parser.add_argument('--inward', required=True, help='Inward issue key')
    link_parser.add_argument('--outward', required=True, help='Outward issue key')
    link_parser.add_argument('--link-type', required=True, help='Link type name')

    # get_user_info
    subparsers.add_parser('get_user_info', help='Get current user info')

    # verify_identity
    subparsers.add_parser('verify_identity', help='Fail unless the credential resolves to a Jira accountId')

    # verify_project_access
    verify_access_parser = subparsers.add_parser(
        'verify_project_access', help='Fail unless the credential has BROWSE_PROJECTS on the project')
    verify_access_parser.add_argument('project_key', help='Project key (e.g., TC)')

    # get_server_info
    subparsers.add_parser('get_server_info', help='Get server info (baseUrl is the site URL for browse links)')

    # get_remote_links
    get_remote_links_parser = subparsers.add_parser('get_remote_links', help='Get remote links for issue')
    get_remote_links_parser.add_argument('issue_key', help='Issue key (e.g., TC-123)')
    get_remote_links_parser.add_argument(
        '--strict',
        action='store_true',
        help='Return the raw endpoint payload instead of coercing a falsey response to []')

    # get_project_metadata
    project_parser = subparsers.add_parser('get_project_metadata', help='Get project metadata')
    project_parser.add_argument('project_key', help='Project key')

    # get_priorities
    subparsers.add_parser('get_priorities', help='Get available priority levels')

    # get_versions
    versions_parser = subparsers.add_parser('get_versions', help='Get project fixVersions')
    versions_parser.add_argument('project_key', help='Project key')
    versions_parser.add_argument('--unreleased-only', action='store_true',
                                 help='Filter to non-released, non-archived versions')

    # Parse and execute
    args = parser.parse_args(argv)

    result = None

    if args.command == 'get_issue':
        result = get_issue(args.issue_key, args.fields)

    elif args.command == 'create_issue':
        labels = [l.strip() for l in args.labels.split(',')] if args.labels else None
        fix_versions = [v.strip() for v in args.fix_versions.split(',')] if args.fix_versions else None
        result = create_issue(
            args.project,
            args.summary,
            args.description_md,
            args.issue_type,
            labels=labels,
            assignee_id=args.assignee_id,
            priority=args.priority,
            fix_versions=fix_versions,
            security=args.security,
        )

    elif args.command == 'update_issue':
        try:
            fields = json.loads(args.fields_json)
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON in --fields-json: {e.msg}", file=sys.stderr)
            print(f"Position: line {e.lineno}, column {e.colno}", file=sys.stderr)
            print("Ensure your JSON is properly formatted with quotes around strings.", file=sys.stderr)
            sys.exit(1)
        update_issue(args.issue_key, fields)
        result = {"updated": True}

    elif args.command == 'add_comment':
        result = add_comment(args.issue_key, args.comment_md)

    elif args.command == 'transition_issue':
        transition_issue(args.issue_key, args.transition_id)
        result = {"transitioned": True}

    elif args.command == 'get_transitions':
        result = get_transitions(args.issue_key)

    elif args.command == 'search_jql':
        if args.all:
            result = search_jql_all(args.jql, args.fields, args.max_results)
        else:
            result = search_jql(args.jql, args.fields, args.max_results, args.next_page_token)

    elif args.command == 'create_link':
        create_link(args.inward, args.outward, args.link_type)
        result = {"linked": True}

    elif args.command == 'get_user_info':
        result = get_user_info()

    elif args.command == 'verify_identity':
        user = verify_identity()
        result = {"accountId": user["accountId"], "displayName": user.get("displayName")}

    elif args.command == 'verify_project_access':
        verify_project_access(args.project_key)
        result = {"projectKey": args.project_key, "BROWSE_PROJECTS": True}

    elif args.command == 'get_server_info':
        result = get_server_info()

    elif args.command == 'get_remote_links':
        result = get_remote_links(args.issue_key, strict=args.strict)

    elif args.command == 'get_project_metadata':
        result = get_project_metadata(args.project_key)

    elif args.command == 'get_priorities':
        result = get_priorities()

    elif args.command == 'get_versions':
        result = get_versions(args.project_key, args.unreleased_only)

    # Print result as JSON. Empty collections ([] or {}) and JSON null are all
    # emitted as valid JSON so callers never hit a misleading "invalid JSON"
    # error on empty stdout. `get_remote_links --strict` relies on this to
    # surface a null payload for validation.
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
