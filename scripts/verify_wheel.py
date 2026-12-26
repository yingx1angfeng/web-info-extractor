"""Verify the installed wheel from a separate Python environment."""

import sys
from pathlib import Path

import web_info_extractor
from web_info_extractor import parse_html


def main() -> None:
    installed_at = Path(web_info_extractor.__file__).resolve()
    if sys.prefix == sys.base_prefix or not installed_at.is_relative_to(
        Path(sys.prefix).resolve()
    ):
        raise SystemExit(
            "Run with the Python interpreter in the wheel test environment."
        )

    html = """
    <title>Wheel Demo</title>
    <a href="/docs">Docs</a>
    <a href="/docs">Duplicate</a>
    <a href="https://example.org/about">About</a>
    """
    result = parse_html(html, "https://example.org/")
    expected = (
        "Wheel Demo",
        ["https://example.org/docs", "https://example.org/about"],
        2,
    )
    if (result.title, result.links, result.count) != expected:
        raise SystemExit(f"Unexpected extraction result: {result!r}")

    print(f"Imported from: {installed_at}")
    print(f"Title: {result.title}")
    print(f"Links: {result.count}")
    for link in result.links:
        print(f"- {link}")
    print("Wheel verification passed.")


if __name__ == "__main__":
    main()
