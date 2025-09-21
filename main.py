"""
Employee Leave Management MCP Example with Leave History.

cd to the `examples/snippets/clients` directory and run:
    uv run server leave_mcp stdio
"""

from mcp.server.fastmcp import FastMCP
from datetime import datetime
import uuid

# Create an MCP server
mcp = FastMCP("LeaveManagement")

# In-memory storage for leave requests
leave_history = {}  # {employee_id: [leave_requests]}
leave_status = {}   # {request_id: {"employee_id":..., "leave_type":..., "days":..., "status":...}}


# Tool: Apply for leave
@mcp.tool()
def apply_leave(employee_id: str, leave_type: str, days: int) -> str:
    """Apply for leave (casual, annual, sick)."""
    request_id = f"R{uuid.uuid4().hex[:6].upper()}"
    request = {
        "request_id": request_id,
        "employee_id": employee_id,
        "leave_type": leave_type,
        "days": days,
        "status": "Pending approval",
        "applied_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    # Save request
    leave_history.setdefault(employee_id, []).append(request)
    leave_status[request_id] = request

    return f"Leave request {request_id} submitted: {employee_id} applied for {days} day(s) of {leave_type} leave."


# Tool: Check leave balance
@mcp.tool()
def check_leave_balance(employee_id: str) -> dict:
    """Check remaining leave balance for an employee."""
    # Example static data (in practice, fetch from DB)
    balances = {
        "E001": {"annual": 12, "casual": 5, "sick": 8},
        "E002": {"annual": 15, "casual": 3, "sick": 10},
        "E003": {"annual": 10, "casual": 5, "sick": 7},
        "E004": {"annual": 5, "casual": 4, "sick": 0},
    }
    return balances.get(employee_id, {"annual": 0, "casual": 0, "sick": 0})


# Tool: Approve leave (manager action)
@mcp.tool()
def approve_leave(request_id: str, approved: bool) -> str:
    """Approve or reject a leave request."""
    if request_id not in leave_status:
        return f"Leave request {request_id} not found."

    status = "Approved" if approved else "Rejected"
    leave_status[request_id]["status"] = status

    # Update history
    emp_id = leave_status[request_id]["employee_id"]
    for req in leave_history.get(emp_id, []):
        if req["request_id"] == request_id:
            req["status"] = status

    return f"Leave request {request_id} has been {status}."


# Resource: Leave request status
@mcp.resource("leave://{request_id}")
def get_leave_status(request_id: str) -> str:
    """Fetch the status of a leave request."""
    if request_id in leave_status:
        req = leave_status[request_id]
        return f"Request {request_id}: {req['leave_type']} ({req['days']} day(s)) - {req['status']}"
    return "Request not found."


# Resource: Employee leave history
@mcp.resource("history://{employee_id}")
def get_leave_history(employee_id: str) -> list:
    """Fetch all leave requests made by an employee."""
    return leave_history.get(employee_id, [])


# Prompt: Notify employee about leave decision
@mcp.prompt()
def notify_employee(employee_id: str, request_id: str, approved: bool) -> str:
    """Generate a notification message for leave decision."""
    if approved:
        return f"Dear {employee_id}, your leave request {request_id} has been approved. Enjoy your time off!"
    else:
        return f"Dear {employee_id}, your leave request {request_id} has been rejected. Please contact HR for details."
