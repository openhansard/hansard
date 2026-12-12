from dataclasses import dataclass
from datetime import datetime
from xml.sax.saxutils import escape, quoteattr

_XML_DECLARATION = '<?xml version="1.0" encoding="UTF-8"?>'
_ATOM_NAMESPACE = "http://www.w3.org/2005/Atom"
ATOM_MEDIA_TYPE = "application/atom+xml"


@dataclass(frozen=True)
class AtomEntry:
    url: str
    title: str
    link_url: str
    published_at: datetime
    summary: str
    is_summary_html: bool


def _get_summary_xml(summary: str, is_summary_html: bool) -> str:
    if is_summary_html:
        return f'<summary type="html">{escape(summary)}</summary>'
    return f"<summary>{escape(summary)}</summary>"


def _get_entry_xml(entry: AtomEntry) -> str:
    published_at_text = entry.published_at.isoformat()
    return (
        "<entry>"
        f"<id>{escape(entry.url)}</id>"
        f"<title>{escape(entry.title)}</title>"
        f'<link rel="alternate" href={quoteattr(entry.link_url)}/>'
        f"<published>{published_at_text}</published>"
        f"<updated>{published_at_text}</updated>"
        f"{_get_summary_xml(entry.summary, entry.is_summary_html)}"
        "</entry>"
    )


def get_atom_feed_xml(
    feed_url: str,
    page_url: str,
    title: str,
    subtitle: str,
    author_name: str,
    updated_at: datetime,
    entries: list[AtomEntry],
) -> str:
    entries_xml = "".join(_get_entry_xml(entry) for entry in entries)
    return (
        f'{_XML_DECLARATION}<feed xmlns="{_ATOM_NAMESPACE}">'
        f"<id>{escape(feed_url)}</id>"
        f"<title>{escape(title)}</title>"
        f"<subtitle>{escape(subtitle)}</subtitle>"
        f"<updated>{updated_at.isoformat()}</updated>"
        f"<author><name>{escape(author_name)}</name></author>"
        f'<link rel="self" type="{ATOM_MEDIA_TYPE}" href={quoteattr(feed_url)}/>'
        f'<link rel="alternate" type="text/html" href={quoteattr(page_url)}/>'
        f"{entries_xml}</feed>"
    )
