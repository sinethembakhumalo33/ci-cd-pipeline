"""Smoke tests executed by the CI pipeline.

Targets the Mouthful Foods homepage (overridable via BASE_URL).
Deliberately small and fast: these prove the pipeline end-to-end;
the full exploratory suite lives in the playwright-automation repo.
"""
import os

BASE_URL = os.getenv("BASE_URL", "https://mouthfulfoods.com/")


def test_homepage_loads(page):
    page.goto(BASE_URL)
    assert "mouthful" in page.title().lower()


def test_homepage_banner_visible(page):
    page.goto(BASE_URL)
    assert page.locator("#banner").first.is_visible()


def test_homepage_signup_cta_present(page):
    page.goto(BASE_URL)
    assert page.locator('a[title="Become a Vendor or Driver"]').first.is_visible()
