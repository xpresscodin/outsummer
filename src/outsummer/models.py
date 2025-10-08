from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Iterable, List, Optional


class MessageDirection(str, Enum):
    INCOMING = "incoming"
    OUTGOING = "outgoing"


@dataclass(slots=True)
class EmailMessage:
    """Represents a single email in a conversation thread."""

    id: str
    subject: str
    sender: str
    recipients: List[str]
    body: str
    sent_at: datetime
    direction: MessageDirection
    conversation_id: str
    in_reply_to: Optional[str] = None

    def is_incoming(self) -> bool:
        return self.direction is MessageDirection.INCOMING

    def is_outgoing(self) -> bool:
        return self.direction is MessageDirection.OUTGOING


@dataclass(slots=True)
class ConversationThread:
    """Collection of emails grouped into a thread."""

    id: str
    messages: List[EmailMessage] = field(default_factory=list)

    def sorted_messages(self) -> List[EmailMessage]:
        return sorted(self.messages, key=lambda message: message.sent_at)

    def first_incoming(self) -> Optional[EmailMessage]:
        return next((m for m in self.sorted_messages() if m.is_incoming()), None)

    def last_outgoing(self) -> Optional[EmailMessage]:
        return next((m for m in reversed(self.sorted_messages()) if m.is_outgoing()), None)

    def add_message(self, message: EmailMessage) -> None:
        self.messages.append(message)

    def __iter__(self) -> Iterable[EmailMessage]:
        return iter(self.sorted_messages())


@dataclass(slots=True)
class TicketSummary:
    """Structured representation of the generated ticket summary."""

    conversation_id: str
    ticket_date: datetime
    summary_text: str
    problem_statement: str
    solution_statement: str
    notes: str
    id_number: Optional[str] = None


@dataclass(slots=True)
class TicketCreationResult:
    """Result payload returned after creating a ticket in the helpdesk system."""

    ticket_id: str
    summary: TicketSummary

