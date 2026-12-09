"""Browser tests: pressing Escape closes the cookie settings dialog."""

import os
import re

import pytest

pytest.importorskip(
    "pytest_playwright", reason="pytest-playwright needs Python >= 3.10"
)

from playwright.sync_api import Page, expect  # noqa: E402

# Playwright's sync API runs an event loop in the test thread; Django's
# live_server fixture touches the database from that thread.
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")

MODAL = "#lcc-cookie-modal"
BANNER = "#lcc-cookie-banner"
SHOWN = re.compile(r"\blcc-show\b")


def _has_consent_cookie(page: Page) -> bool:
    return any(c["name"] == "cookie-consent" for c in page.context.cookies())


def test_escape_closes_open_settings_without_saving(page: Page, live_server) -> None:
    page.goto(live_server.url)
    page.click("#lcc-show-settings")
    expect(page.locator(MODAL)).to_have_class(SHOWN)

    page.keyboard.press("Escape")

    expect(page.locator(MODAL)).not_to_have_class(SHOWN)
    expect(page.locator(BANNER)).to_have_class(SHOWN)
    assert not _has_consent_cookie(page)


def test_escape_with_closed_settings_changes_nothing(page: Page, live_server) -> None:
    page.goto(live_server.url)
    expect(page.locator(BANNER)).to_have_class(SHOWN)

    page.keyboard.press("Escape")

    expect(page.locator(BANNER)).to_have_class(SHOWN)
    expect(page.locator(MODAL)).not_to_have_class(SHOWN)
    assert not _has_consent_cookie(page)
