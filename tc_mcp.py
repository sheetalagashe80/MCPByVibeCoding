import os
import csv
from typing import List, Dict, Optional
from mcp.server.fastmcp import FastMCP

# Create the FastMCP server
mcp = FastMCP("VWO Test Cases", host="127.0.0.1", port=8000)

# Path to the CSV file relative to this script
CSV_PATH = os.path.join(os.path.dirname(__file__), "testcases_vwo_100.csv")

def load_test_cases() -> List[Dict[str, str]]:
    """Loads all test cases from the CSV file into a list of dicts."""
    if not os.path.exists(CSV_PATH):
        return []
    with open(CSV_PATH, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        return list(reader)

@mcp.tool()
def list_test_cases(limit: int = 20, offset: int = 0) -> str:
    """
    List test cases with basic info (ID, summary, priority, module).
    Supports pagination via limit and offset.
    """
    test_cases = load_test_cases()
    paginated = test_cases[offset : offset + limit]
    if not paginated:
        return "No test cases found."
    
    lines = []
    lines.append(f"Showing test cases {offset + 1} to {min(offset + limit, len(test_cases))} of {len(test_cases)}:")
    for tc in paginated:
        lines.append(
            f"- **{tc.get('id', '')}** ({tc.get('jira_id', '')}): {tc.get('summary', '')} "
            f"[Priority: {tc.get('priority', '')}, Module: {tc.get('module', '')}]"
        )
    return "\n".join(lines)

@mcp.tool()
def get_test_case_by_id(test_case_id: str) -> str:
    """
    Get detailed information about a single testcase by its ID (e.g., TC-00001 or VWO-2989).
    """
    test_cases = load_test_cases()
    tc_id_clean = test_case_id.strip().upper()
    for tc in test_cases:
        if tc.get("id", "").upper() == tc_id_clean or tc.get("jira_id", "").upper() == tc_id_clean:
            details = [
                f"# Test Case: {tc.get('id', '')} - {tc.get('jira_id', '')}",
                f"**Summary:** {tc.get('summary', '')}",
                f"**Module:** {tc.get('module', '')}",
                f"**Priority:** {tc.get('priority', '')}",
                f"**Severity:** {tc.get('severity', '')}",
                f"**Labels:** {tc.get('labels', '')}",
                f"**Preconditions:** {tc.get('preconditions', '')}",
                f"**Steps:**\n{tc.get('steps', '')}",
                f"**Expected Result:** {tc.get('expected_result', '')}",
                f"**Test Type:** {tc.get('test_type', '')}",
                f"**Owner:** {tc.get('owner', '')}",
                f"**Sprint:** {tc.get('sprint', '')}",
                f"**Status:** {tc.get('status', '')}"
            ]
            return "\n\n".join(details)
    return f"Test case with ID or JIRA ID '{test_case_id}' not found."

@mcp.tool()
def search_test_cases(
    query: Optional[str] = None,
    priority: Optional[str] = None,
    severity: Optional[str] = None,
    module: Optional[str] = None,
    status: Optional[str] = None,
    owner: Optional[str] = None,
    labels: Optional[str] = None
) -> str:
    """
    Search test cases by priority, severity, module, status, owner, labels, or free-text query.
    
    Args:
        query: Free-text search matching summary, preconditions, steps, or expected result.
        priority: Filter by priority (e.g., P0, P1, P2, P3).
        severity: Filter by severity (e.g., Blocker, Critical, Major, Minor, Trivial).
        module: Filter by module name (e.g., Editor, Reports, Goals).
        status: Filter by status (e.g., Active, Draft, Archived).
        owner: Filter by owner name or email.
        labels: Filter by labels (comma-separated, e.g., 'regression,smoke').
    """
    test_cases = load_test_cases()
    filtered = []
    
    for tc in test_cases:
        # Check priority
        if priority and tc.get("priority", "").strip().upper() != priority.strip().upper():
            continue
        # Check severity
        if severity and tc.get("severity", "").strip().upper() != severity.strip().upper():
            continue
        # Check module
        if module and tc.get("module", "").strip().upper() != module.strip().upper():
            continue
        # Check status
        if status and tc.get("status", "").strip().upper() != status.strip().upper():
            continue
        # Check owner
        if owner and owner.strip().lower() not in tc.get("owner", "").lower():
            continue
        # Check labels
        if labels:
            tc_labels = [l.strip().lower() for l in tc.get("labels", "").split("|")]
            search_labels = [l.strip().lower() for l in labels.split(",")]
            if not any(sl in tc_labels for sl in search_labels):
                continue
                
        # Check free-text query
        if query:
            query_lower = query.lower()
            match = (
                query_lower in tc.get("summary", "").lower() or
                query_lower in tc.get("preconditions", "").lower() or
                query_lower in tc.get("steps", "").lower() or
                query_lower in tc.get("expected_result", "").lower() or
                query_lower in tc.get("id", "").lower() or
                query_lower in tc.get("jira_id", "").lower()
            )
            if not match:
                continue
                
        filtered.append(tc)
        
    if not filtered:
        return "No matching test cases found."
        
    lines = []
    lines.append(f"Found {len(filtered)} matching test cases:")
    for tc in filtered:
        lines.append(
            f"- **{tc.get('id', '')}** ({tc.get('jira_id', '')}): {tc.get('summary', '')} "
            f"[Priority: {tc.get('priority', '')}, Module: {tc.get('module', '')}, Status: {tc.get('status', '')}]"
        )
    return "\n".join(lines)

if __name__ == "__main__":
    print("Starting MCP server on http://127.0.0.1:8000 ...")
    mcp.run(transport="sse")
