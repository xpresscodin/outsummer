from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from .models import ConversationThread, EmailMessage, TicketSummary
from .parsing import find_id_number, sanitize_body


class ConversationSummarizer(ABC):
    """Abstract base class for summarization engines."""

    @abstractmethod
    def summarize(self, thread: ConversationThread) -> TicketSummary:
        raise NotImplementedError


class RuleBasedSummarizer(ConversationSummarizer):
    """Deterministic summarizer used for testing or as a safe fallback."""

    def summarize(self, thread: ConversationThread) -> TicketSummary:
        ordered = list(thread)
        if not ordered:
            raise ValueError("Cannot summarize an empty thread")

        first_incoming = thread.first_incoming() or ordered[0]
        last_outgoing = thread.last_outgoing() or ordered[-1]

        problem = self._build_problem_statement(first_incoming)
        solution = self._build_solution_statement(last_outgoing)
        notes = self._build_notes(ordered)
        id_number = find_id_number(message.body for message in ordered)
        summary_text = self._format_summary(
            ticket_date=ordered[-1].sent_at,
            problem=problem,
            solution=solution,
            notes=notes,
            id_number=id_number,
        )
        return TicketSummary(
            conversation_id=thread.id,
            ticket_date=ordered[-1].sent_at,
            summary_text=summary_text,
            problem_statement=problem,
            solution_statement=solution,
            notes=notes,
            id_number=id_number,
        )

    def _build_problem_statement(self, message: EmailMessage) -> str:
        body = sanitize_body(message.body)
        return f"The customer reported that {body}."

    def _build_solution_statement(self, message: EmailMessage) -> str:
        body = sanitize_body(message.body)
        if message.is_incoming():
            return "The customer was advised that the team was awaiting additional information."
        return f"The customer was advised that {body}."

    def _build_notes(self, messages: List[EmailMessage]) -> str:
        if len(messages) <= 2:
            return ""
        exchanges = []
        for msg in messages[1:-1]:
            if msg.is_incoming():
                exchanges.append(f"Customer follow-up: {sanitize_body(msg.body)}")
            else:
                exchanges.append(f"Agent response: {sanitize_body(msg.body)}")
        return " ".join(exchanges)

    def _format_summary(
        self,
        ticket_date: datetime,
        problem: str,
        solution: str,
        notes: str,
        id_number: Optional[str],
    ) -> str:
        date_str = ticket_date.strftime("%Y-%m-%d")
        note_text = f" Notes: {notes}" if notes else ""
        id_text = (
            f" ID number {id_number}."
            if id_number
            else " The customer did not provide an ID number."
        )
        return f"[{date_str}] {problem} {solution}{id_text}{note_text}".strip()


class OpenAILikeSummarizer(ConversationSummarizer):
    """Summarizer that delegates to a large language model via a client interface."""

    def __init__(self, client: "LLMClient") -> None:
        self._client = client

    def summarize(self, thread: ConversationThread) -> TicketSummary:
        prompt = self._build_prompt(thread)
        response = self._client.complete(prompt)
        problem, solution, notes, summary = self._parse_response(response, thread)
        id_number = find_id_number(message.body for message in thread)
        return TicketSummary(
            conversation_id=thread.id,
            ticket_date=thread.sorted_messages()[-1].sent_at,
            summary_text=summary,
            problem_statement=problem,
            solution_statement=solution,
            notes=notes,
            id_number=id_number,
        )

    def _build_prompt(self, thread: ConversationThread) -> str:
        lines: List[str] = [
            "You are a helpdesk analyst summarizing Outlook email threads.",
            "Summaries must:",
            "- Use third person and past tense.",
            "- Begin problem statements with 'The customer reported/stated/...'.",
            "- Begin solution statements with 'The customer was advised/recommended/...'.",
            "- Mention whether an ID number was provided. IDs start with 0, 100, or 620 and are 8-9 digits.",
            "- Include a Notes section if there were multiple exchanges for more info.",
            "- Produce compact results ready to paste into Kayako.",
        ]
        for message in thread:
            direction = "INCOMING" if message.is_incoming() else "OUTGOING"
            lines.append(
                f"[{direction}] {message.sent_at.isoformat()} - {message.sender}: {sanitize_body(message.body)}"
            )
        lines.append(
            "Return JSON with keys problem_statement, solution_statement, notes, formatted_summary."
        )
        return "\n".join(lines)

    def _parse_response(
        self, response: str, thread: ConversationThread
    ) -> tuple[str, str, str, str]:
        """Parse the LLM response, falling back to rule-based formatting on errors."""

        import json

        try:
            data = json.loads(response)
            problem = str(data["problem_statement"]).strip()
            solution = str(data["solution_statement"]).strip()
            notes = str(data.get("notes", "")).strip()
            formatted = str(data["formatted_summary"]).strip()
            return problem, solution, notes, formatted
        except Exception:
            fallback = RuleBasedSummarizer().summarize(thread)
            return (
                fallback.problem_statement,
                fallback.solution_statement,
                fallback.notes,
                fallback.summary_text,
            )


class LLMClient(ABC):
    """Interface for text completion providers such as OpenAI."""

    @abstractmethod
    def complete(self, prompt: str) -> str:
        raise NotImplementedError

