
import httpx
from mcp.server import MCPServer
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import Context
from mcp.shared.exceptions import NoBackChannelError
from pydantic import AnyHttpUrl, ValidationError

from app.services.auth_service import MCPAPIKeyVerifier
from app.services.hr_api_client import HRAPIClient
from app.tools.ticket_tool import (
    TicketApproval,
    TicketDraft,
    create_local_ticket,
)

MCP_RESOURCE_URL = "http://127.0.0.1:8001/mcp"

mcp = MCPServer(
    "Day 21 HR Knowledge MCP Server",
    token_verifier=MCPAPIKeyVerifier(),
    auth=AuthSettings(
        issuer_url=AnyHttpUrl("https://auth.example.com"),
        resource_server_url=AnyHttpUrl(MCP_RESOURCE_URL),
        required_scopes=["mcp:access"],
        validate_token_resource=True,
    ),
)

hr_client = HRAPIClient()


@mcp.tool()
def ping() -> dict[str, str]:
    """Check that the MCP server is responding."""
    return {"status": "ok", "message": "MCP server is ready"}


@mcp.tool()
async def search_knowledge(
    question: str,
    ctx: Context,
) -> dict:
    """Search HR policies using the authenticated employee's HR session."""

    # Validate the question before sending it to the HR API.
    question = question.strip()

    if len(question) < 3 or len(question) > 1000:
        return {
            "error": "Question must contain between 3 and 1000 characters."
        }

    # Read the employee's HR token from the separate request header.
    headers = ctx.headers or {}

    hr_authorization = next(
        (
            value
            for key, value in headers.items()
            if key.lower() == "x-hr-authorization"
        ),
        None,
    )

    if not hr_authorization or not hr_authorization.startswith("Bearer "):
        return {
            "error": "A valid HR authorization header is required."
        }

    access_token = hr_authorization.removeprefix("Bearer ").strip()

    if not access_token:
        return {
            "error": "The HR access token is missing."
        }

    # The HR API independently validates the token and employee permissions.
    try:
        return await hr_client.search_policy(question, access_token)

    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 401:
            return {"error": "The HR session is invalid or expired."}

        if exc.response.status_code == 403:
            return {"error": "You do not have permission to access this policy."}

        return {"error": "The HR policy service returned an error."}

    except httpx.RequestError:
        return {"error": "The HR policy service is currently unavailable."}

@mcp.tool()
async def create_ticket(
    title: str,
    description: str,
    ctx: Context,
) -> dict:
    """Create a support ticket only after explicit human approval."""

    # 1. Validate the proposed ticket details.
    try:
        draft = TicketDraft(
            title=title,
            description=description,
        )
    except ValidationError:
        return {
            "created": False,
            "error": "Invalid ticket title or description.",
        }

    # 2. Ask the human to review and approve the ticket.
    try:
        result = await ctx.elicit(
            message=(
                "Please review this support ticket before creation.\n"
                f"Title: {draft.title}\n"
                f"Description: {draft.description}\n"
                "Do you approve creating this ticket?"
            ),
            schema=TicketApproval,
        )
    except NoBackChannelError as exc:
        print(f"Elicitation unavailable: {exc}")
        return {
            "created": False,
            "message": "Confirmation failed. No ticket was created.",
        }

    # 3. Decline and cancellation must never create a ticket.
    if result.action != "accept":
        return {
            "created": False,
            "message": "No ticket was created.",
            "confirmation": result.action,
        }

    # 4. Require explicit Boolean approval.
    if result.data is None or result.data.approved is not True:
        return {
            "created": False,
            "message": "Explicit approval was not received. No ticket was created.",
        }

    # 5. Create the local demo ticket only after approval.
    ticket = create_local_ticket(
        title=draft.title,
        description=draft.description,
    )

    return {
        "created": True,
        "ticket": ticket,
        "notice": "This is a local demonstration ticket, not a real helpdesk record.",
    }

if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8001,
        json_response=False,
    )
