"""Fetch a single page and collect its links without following them."""

from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup


@dataclass
class PageInfo:
    title: str
    links: list[str]

    @property
    def count(self) -> int:
        return len(self.links)


def parse_html(html: str | bytes, base_url: str) -> PageInfo:
    """Resolve links against the final page URL, preserving their first occurrence."""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    links: dict[str, None] = {}
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href or href.startswith("#"):
            continue
        try:
            url = urljoin(base_url, href)
            parts = urlsplit(url)
            if parts.scheme not in {"http", "https"} or not parts.hostname:
                continue
            if any(char.isspace() for char in parts.netloc):
                continue
            # Accessing port validates both its syntax and its range.
            _ = parts.port
        except ValueError:
            continue
        links[url] = None
    return PageInfo(title, list(links))


class WebInfoExtractor:
    def __init__(self, timeout: float = 10.0) -> None:
        self.timeout = timeout

    def extract(self, url: str) -> PageInfo:
        """Fetch one page. Propagate HTTP and network errors to the caller."""
        response = requests.get(url, timeout=self.timeout)
        response.raise_for_status()
        return parse_html(response.content, response.url)
