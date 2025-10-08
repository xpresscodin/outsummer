from datetime import datetime

from outsummer.models import ConversationThread, EmailMessage, MessageDirection
from outsummer.summarizer import RuleBasedSummarizer


def make_message(idx: int, direction: MessageDirection, body: str, sender: str = "user@example.com"):
    return EmailMessage(
        id=str(idx),
        subject="Test",
        sender=sender,
        recipients=["agent@helpdesk"],
        body=body,
        sent_at=datetime(2025, 5, 1, 8, idx, 0),
        direction=direction,
        conversation_id="conv-1",
    )


def test_generates_problem_solution_and_notes():
    thread = ConversationThread(
        id="conv-1",
        messages=[
            make_message(1, MessageDirection.INCOMING, "My laptop was not turning on 100123456"),
            make_message(2, MessageDirection.OUTGOING, "We recommended checking the power cable."),
            make_message(3, MessageDirection.INCOMING, "I tried that but it still failed."),
            make_message(4, MessageDirection.OUTGOING, "We scheduled a depot repair."),
        ],
    )

    summary = RuleBasedSummarizer().summarize(thread)

    assert "The customer reported" in summary.problem_statement
    assert "The customer was advised" in summary.solution_statement
    assert summary.id_number == "100123456"
    assert "Notes:" in summary.summary_text
    assert "depot repair" in summary.summary_text


def test_handles_missing_id_number():
    thread = ConversationThread(
        id="conv-2",
        messages=[
            make_message(1, MessageDirection.INCOMING, "Unable to access VPN"),
            make_message(2, MessageDirection.OUTGOING, "We reset the VPN profile."),
        ],
    )

    summary = RuleBasedSummarizer().summarize(thread)

    assert "did not provide an ID number" in summary.summary_text

