import sys
from unittest.mock import Mock

import pytest
import requests

from web_info_extractor import WebInfoExtractor, main, parse_html

BASE_URL = "https://example.org/news/index.html"


def test_extracts_title_and_absolute_links_in_first_seen_order():
    page = parse_html(
        """
        <title> Example News </title>
        <a href="../docs">Docs</a>
        <a href="http://other.example/about">About</a>
        <a href="https://example.org/docs">Duplicate docs</a>
        <a href="//example.org/help">Help</a>
        """,
        BASE_URL,
    )

    assert page.title == "Example News"
    assert page.links == [
        "https://example.org/docs",
        "http://other.example/about",
        "https://example.org/help",
    ]
    assert page.count == 3


def test_missing_title_keeps_valid_links():
    page = parse_html('<a href="today">Today</a>', BASE_URL)
    assert page.title == ""
    assert page.links == ["https://example.org/news/today"]
    assert page.count == 1


def test_page_with_no_valid_links():
    page = parse_html(
        """
        <title>No links</title>
        <a>No href</a>
        <a href=" ">Empty</a>
        <a href="#section">Same-page anchor</a>
        <a href="mailto:staff@example.org">Email</a>
        <a href="javascript:void(0)">Script</a>
        <a href="http:///path">Missing host</a>
        <a href="https://bad host.example/">Invalid host</a>
        <a href="https://example.org:99999/">Invalid port</a>
        """,
        BASE_URL,
    )

    assert (page.title, page.links, page.count) == ("No links", [], 0)


def test_extract_uses_timeout_and_final_response_url(monkeypatch):
    response = Mock(
        content=b'<title>Redirected</title><a href="doc">Doc</a>',
        url="https://final.example/docs/",
    )
    get = Mock(return_value=response)
    monkeypatch.setattr(requests, "get", get)

    page = WebInfoExtractor(timeout=2.5).extract(BASE_URL)

    get.assert_called_once_with(BASE_URL, timeout=2.5)
    response.raise_for_status.assert_called_once_with()
    assert page.title == "Redirected"
    assert page.links == ["https://final.example/docs/doc"]
    assert page.count == 1


def test_extract_raises_on_http_error(monkeypatch):
    response = requests.Response()
    response.status_code = 404
    response.url = BASE_URL
    get = Mock(return_value=response)
    monkeypatch.setattr(requests, "get", get)

    with pytest.raises(requests.HTTPError) as error:
        WebInfoExtractor().extract(BASE_URL)

    assert error.value.response is response
    get.assert_called_once_with(BASE_URL, timeout=10.0)


def test_cli_prints_result(monkeypatch, capsys):
    response = Mock(
        content=b'<title>Demo</title><a href="/docs">Doc</a>',
        url=BASE_URL,
    )
    monkeypatch.setattr(requests, "get", Mock(return_value=response))
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", BASE_URL])

    main()

    captured = capsys.readouterr()
    assert captured.out.splitlines() == [
        "Title: Demo",
        "Links: 1",
        "- https://example.org/docs",
    ]
    assert captured.err == ""


def test_cli_reports_timeout_and_exits_with_status_one(monkeypatch, capsys):
    get = Mock(side_effect=requests.Timeout("timed out"))
    monkeypatch.setattr(requests, "get", get)
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", BASE_URL])

    with pytest.raises(SystemExit) as error:
        main()

    captured = capsys.readouterr()
    assert error.value.code == 1
    assert captured.out == ""
    assert captured.err == "Request failed: timed out\n"
    get.assert_called_once_with(BASE_URL, timeout=10.0)
