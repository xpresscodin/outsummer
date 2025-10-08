from datetime import datetime

from outsummer.models import ConversationThread, EmailMessage, MessageDirection
from outsummer.outlook_client import FakeOutlookClient
from outsummer.service import build_default_service


def make_thread(conversation_id: str) -> ConversationThread:
    return ConversationThread(
        id=conversation_id,
        messages=[
            EmailMessage(
                id=f"{conversation_id}-1",
                subject="Password reset",
                sender="user@example.com",
                recipients=["agent@helpdesk"],
                body="I cannot reset my password 620123456",
                sent_at=datetime(2025, 5, 1, 9, 0, 0),
                direction=MessageDirection.INCOMING,
                conversation_id=conversation_id,
            ),
            EmailMessage(
                id=f"{conversation_id}-2",
                subject="Password reset",
                sender="agent@helpdesk",
                recipients=["user@example.com"],
                body="We advised the customer to use the self-service portal.",
                sent_at=datetime(2025, 5, 1, 9, 30, 0),
                direction=MessageDirection.OUTGOING,
                conversation_id=conversation_id,
            ),
        ],
    )


def test_service_returns_summaries():
    client = FakeOutlookClient([make_thread("conv-1")])
    service = build_default_service(client)

    summaries = service.summarize_range(
        datetime(2025, 5, 1, 0, 0, 0),
        datetime(2025, 5, 2, 0, 0, 0),
    )

    assert len(summaries) == 1
    assert summaries[0].id_number == "620123456"
    assert summaries[0].summary_text.startswith("1. [2025-05-01]")
