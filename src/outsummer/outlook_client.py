from __future__ import annotations

from datetime import datetime
from typing import Dict, Iterable, List, Optional

try:  # pragma: no cover - optional dependency for production use
    import httpx
except ImportError:  # pragma: no cover
    httpx = None  # type: ignore

from .models import ConversationThread, EmailMessage, MessageDirection


class OutlookClient:
    """Client wrapper around Microsoft Graph to retrieve Outlook messages."""

    GRAPH_ENDPOINT = "https://graph.microsoft.com/v1.0/me/messages"

    def __init__(
        self,
        token: str,
        *,
        helpdesk_domain: str = "@helpdesk",
        session: Optional[httpx.Client] = None,
    ) -> None:
        self._token = token
        self._session = session
        if self._session is None and httpx is not None:
            self._session = httpx.Client(timeout=30.0)
        self._helpdesk_domain = helpdesk_domain

    def fetch_threads(self, start: datetime, end: datetime) -> List[ConversationThread]:
        """Fetch Outlook messages within the range and group them by conversation id."""

        if self._session is None:  # pragma: no cover
            raise RuntimeError("HTTP session is unavailable; install httpx or provide a custom session")

        params = {
            "$filter": f"receivedDateTime ge {start.isoformat()} and receivedDateTime le {end.isoformat()}",
            "$orderby": "receivedDateTime asc",
            "$top": 999,
        }
        headers = {"Authorization": f"Bearer {self._token}"}
        response = self._session.get(self.GRAPH_ENDPOINT, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()
        messages = [self._deserialize(item) for item in data.get("value", [])]
        return self._group_by_conversation(messages)

    def _deserialize(self, payload: Dict) -> EmailMessage:
        sender_address = payload.get("from", {}).get("emailAddress", {}).get("address", "")
        direction = (
            MessageDirection.OUTGOING
            if sender_address.lower().endswith(self._helpdesk_domain.lower())
            else MessageDirection.INCOMING
        )
        sent_at_raw = payload.get("sentDateTime") or payload.get("receivedDateTime")
        if sent_at_raw and sent_at_raw.endswith("Z"):
            sent_at_raw = sent_at_raw.replace("Z", "+00:00")
        return EmailMessage(
            id=str(payload["id"]),
            subject=payload.get("subject", ""),
            sender=payload.get("from", {}).get("emailAddress", {}).get("address", "unknown"),
            recipients=[
                recipient.get("emailAddress", {}).get("address", "unknown")
                for recipient in payload.get("toRecipients", [])
            ],
            body=payload.get("body", {}).get("content", ""),
            sent_at=datetime.fromisoformat(sent_at_raw) if sent_at_raw else datetime.utcnow(),
            direction=direction,
            conversation_id=str(payload.get("conversationId", payload.get("id"))),
            in_reply_to=payload.get("inReplyToId"),
        )

    def _group_by_conversation(self, messages: Iterable[EmailMessage]) -> List[ConversationThread]:
        buckets: Dict[str, ConversationThread] = {}
        for message in messages:
            buckets.setdefault(message.conversation_id, ConversationThread(id=message.conversation_id))
            buckets[message.conversation_id].add_message(message)
        return [thread for _, thread in sorted(buckets.items(), key=lambda item: item[0])]


class FakeOutlookClient(OutlookClient):
    """Testing double that accepts pre-built messages instead of calling the Graph API."""

    def __init__(self, threads: Iterable[ConversationThread], *, helpdesk_domain: str = "@helpdesk") -> None:
        self._threads = list(threads)
        super().__init__(token="fake-token", helpdesk_domain=helpdesk_domain, session=None)

    def fetch_threads(self, start: datetime, end: datetime) -> List[ConversationThread]:
        filtered = []
        for thread in self._threads:
            messages = [m for m in thread if start <= m.sent_at <= end]
            if messages:
                filtered.append(ConversationThread(id=thread.id, messages=messages))
        return filtered

