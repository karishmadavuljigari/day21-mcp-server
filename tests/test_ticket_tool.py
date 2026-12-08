
import pytest
from pydantic import ValidationError

from app.tools.ticket_tool import (
    TicketDraft,
    create_local_ticket,
    created_tickets,
)


def test_valid_ticket_draft():
    draft = TicketDraft(
        title="Unable to access HR portal",
        description="I cannot log in to the HR portal.",
    )

    assert draft.title == "Unable to access HR portal"


def test_ticket_title_must_have_at_least_five_characters():
    with pytest.raises(ValidationError):
        TicketDraft(
            title="Help",
            description="I cannot log in to the HR portal.",
        )


def test_ticket_description_must_have_at_least_ten_characters():
    with pytest.raises(ValidationError):
        TicketDraft(
            title="Unable to access HR portal",
            description="Broken",
        )


def test_create_local_ticket():
    created_tickets.clear()

    ticket = create_local_ticket(
        title="Unable to access HR portal",
        description="I cannot log in to the HR portal.",
    )

    assert ticket["ticket_id"].startswith("DEMO-")
    assert ticket["status"] == "OPEN"
    assert ticket in created_tickets
