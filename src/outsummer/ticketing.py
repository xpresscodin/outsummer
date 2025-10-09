from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

try:  # pragma: no cover
    import httpx
except ImportError:  # pragma: no cover
    httpx = None  # type: ignore

from .models import TicketCreationResult, TicketSummary


@dataclass
class KayakoConfig:
    base_url: str
    api_key: str
    api_secret: str


class KayakoClient:
    """Minimal Kayako ticket client leveraging the REST API."""

    def __init__(self, config: KayakoConfig, session: Optional[httpx.Client] = None) -> None:
        self._config = config
        self._session = session
        if self._session is None and httpx is not None:
            self._session = httpx.Client(timeout=30.0)

    def create_ticket(self, summary: TicketSummary) -> TicketCreationResult:
        payload = {
            "subject": summary.problem_statement[:120],
            "content": summary.summary_text,
            "custom_fields": {
                "helpdesk_id": summary.id_number or "missing",
            },
        }
        if self._session is None:  # pragma: no cover
            raise RuntimeError("HTTP session is unavailable; install httpx or provide a custom session")

        response = self._session.post(
            f"{self._config.base_url}/tickets",
            json=payload,
            auth=(self._config.api_key, self._config.api_secret),
        )
        response.raise_for_status()
        data = response.json()
        return TicketCreationResult(ticket_id=str(data["id"]), summary=summary)


class NullTicketClient(KayakoClient):
    """No-op client used when ticket creation should be skipped."""

    def __init__(self) -> None:
        super().__init__(KayakoConfig(base_url="", api_key="", api_secret=""), session=None)

    def create_ticket(self, summary: TicketSummary) -> TicketCreationResult:
        return TicketCreationResult(ticket_id="dry-run", summary=summary)
