from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field


class TicketDraft(BaseModel):
    """Validate the ticket details submitted by the caller."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=5, max_length=120)

    description: str = Field(min_length=10, max_length=1000)


class TicketApproval(BaseModel):
    """Require explicit human approval before ticket creation."""

    model_config = ConfigDict(extra="forbid")

    approved: bool


# Local demonstration storage.
# Records exist only while the MCP server process is running.
created_tickets = []


def create_local_ticket(title: str, description: str) -> dict:
    """Create a local demonstration ticket record."""

    ticket = {
        "ticket_id": f"DEMO-{uuid4().hex[:8].upper()}",
        "title": title,
        "description": description,
        "status": "OPEN",
    }

    created_tickets.append(ticket)

    return ticket