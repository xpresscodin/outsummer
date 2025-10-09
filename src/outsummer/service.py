from __future__ import annotations

from dataclasses import dataclass
import re
from datetime import datetime
from typing import Iterable, List, Optional

from .models import ConversationThread, TicketCreationResult, TicketSummary
from .outlook_client import OutlookClient
from .summarizer import ConversationSummarizer, RuleBasedSummarizer
from .ticketing import KayakoClient, NullTicketClient


@dataclass
class SummarizationService:
    outlook_client: OutlookClient
    summarizer: ConversationSummarizer
    ticket_client: KayakoClient = NullTicketClient()

    def summarize_range(self, start: datetime, end: datetime) -> List[TicketSummary]:
        threads = self.outlook_client.fetch_threads(start, end)
        summaries: List[TicketSummary] = []
        for index, thread in enumerate(threads, start=1):
            summary = self.summarizer.summarize(thread)
            summary.summary_text = self._apply_index(summary.summary_text, index)
            summaries.append(summary)
        return summaries

    def summarize_and_create_tickets(
        self, start: datetime, end: datetime
    ) -> List[TicketCreationResult]:
        summaries = self.summarize_range(start, end)
        return [self.ticket_client.create_ticket(summary) for summary in summaries]

    @staticmethod
    def _apply_index(text: str, index: int) -> str:
        stripped = text.strip()
        stripped = re.sub(r"^\d+\.\s*", "", stripped)
        return f"{index}. {stripped}"


def build_default_service(
    outlook_client: OutlookClient,
    summarizer: Optional[ConversationSummarizer] = None,
    ticket_client: Optional[KayakoClient] = None,
) -> SummarizationService:
    return SummarizationService(
        outlook_client=outlook_client,
        summarizer=summarizer or RuleBasedSummarizer(),
        ticket_client=ticket_client or NullTicketClient(),
    )
