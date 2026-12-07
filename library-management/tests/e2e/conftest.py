"""
File:        tests/e2e/conftest.py
Author:      Group 9 (Ivan Lin, Bharat Jassal)
Description: Shared setup for the Assignment 4 Playwright E2E tests.
             The tests drive a real browser against a running server
             (local Flask or the Docker container), so nothing here
             imports the app or uses test_client().
             Set E2E_BASE_URL to point somewhere other than port 5000.
"""

import os
import urllib.request
import uuid

import pytest

BASE_URL = os.environ.get("E2E_BASE_URL", "http://127.0.0.1:5000").rstrip("/")


@pytest.fixture(scope="session")
def base():
    """Fail early with a clear message if no server is listening."""
    try:
        urllib.request.urlopen(BASE_URL + "/", timeout=3)
    except OSError:
        pytest.fail(
            f"No app at {BASE_URL}. Start it first: `python run.py` "
            "or `docker run --rm -p 5000:5000 cisc327-a4`."
        )
    return BASE_URL


@pytest.fixture
def uid():
    """Short unique tag so each test makes its own data (in-memory store is shared)."""
    return uuid.uuid4().hex[:8]
