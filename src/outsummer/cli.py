from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

import typer

from .config import DateRange, Settings
from .outlook_client import OutlookClient
from .service import SummarizationService, build_default_service
from .summarizer import OpenAILikeSummarizer, RuleBasedSummarizer
from .ticketing import KayakoClient, KayakoConfig, NullTicketClient

app = typer.Typer(help="Summarize Outlook emails and prepare Kayako tickets.")


def _load_service(
    use_openai: bool,
    create_tickets: bool,
) -> SummarizationService:
    settings = Settings()
    outlook_client = OutlookClient(
        token=settings.microsoft_token,
        helpdesk_domain=settings.helpdesk_domain,
    )
    if use_openai and settings.openai_api_key:
        from .llm import OpenAIClient

        summarizer = OpenAILikeSummarizer(OpenAIClient(settings.openai_api_key))
    else:
        summarizer = RuleBasedSummarizer()

    if create_tickets and settings.kayako_base_url:
        ticket_client = KayakoClient(
            KayakoConfig(
                base_url=settings.kayako_base_url,
                api_key=settings.kayako_api_key,
                api_secret=settings.kayako_api_secret,
            )
        )
    else:
        ticket_client = NullTicketClient()

    return build_default_service(outlook_client, summarizer, ticket_client)


@app.command()
def summarize(
    start: str = typer.Option(..., help="Start date in ISO format"),
    end: str = typer.Option(..., help="End date in ISO format"),
    output: Optional[Path] = typer.Option(None, help="File to write the summaries to"),
    create_tickets: bool = typer.Option(False, help="Create tickets in Kayako"),
    use_openai: bool = typer.Option(False, help="Use OpenAI for summarization"),
) -> None:
    """Summarize Outlook messages in the given date range."""

    date_range = DateRange.from_strings(start, end)
    service = _load_service(use_openai=use_openai, create_tickets=create_tickets)
    summaries = service.summarize_range(date_range.start, date_range.end)

    if output:
        output.write_text("\n\n".join(summary.summary_text for summary in summaries), encoding="utf-8")
        typer.echo(f"Wrote {len(summaries)} summaries to {output}")
    else:
        for summary in summaries:
            typer.echo(summary.summary_text)
            typer.echo()

    if create_tickets:
        typer.echo("Ticket creation enabled; summaries have been sent to Kayako.")

