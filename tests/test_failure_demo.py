"""Deliberately failing test for the failed-pipeline demonstration.

Skipped by default. The GitHub Actions workflow's manual
`failure_demo` dispatch input runs it with RUN_FAILURE_DEMO=1,
turning the job red so the failure path (artifact upload,
screenshots, job summary, notification issue) can be shown
without ever breaking `main`.
"""
import os

import pytest

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_FAILURE_DEMO") != "1",
    reason="failure demo disabled — dispatch the workflow with failure_demo=true to enable",
)


def test_deliberate_failure_for_pipeline_demo(page):
    page.goto(os.getenv("BASE_URL", "https://mouthfulfoods.com/"))
    # Intentionally wrong: the real title contains "MouthFul Foods".
    assert "this-title-will-never-match" in page.title().lower()
