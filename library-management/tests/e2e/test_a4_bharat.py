"""CISC 327 A4 - End-to-end tests for the Loans page (Bharat, Member B).

Workflow 1 (success):  check out a book, then return it.
Workflow 2 (boundary): try to check out a book ID that does not exist.
"""

import os
import uuid

from playwright.sync_api import Page, expect

BASE_URL = os.environ.get("E2E_BASE_URL", "http://127.0.0.1:5000")
NONEXISTENT_BOOK_ID = "999999"


def unique(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def add_book(page: Page, title: str, copies: int) -> str:
    """Add a book on the Books page and return its ID from the table."""
    page.goto(f"{BASE_URL}/ui/books")
    page.get_by_label("Title").fill(title)
    page.get_by_label("Author").fill("E2E Author")
    page.get_by_label("ISBN").fill("9780000000002")
    page.get_by_label("Total Copies").fill(str(copies))
    page.get_by_role("button", name="Add Book").click()
    row = book_row(page, title)
    expect(row).to_have_count(1)
    return row.locator("td").nth(0).inner_text().strip()


def add_member(page: Page, name: str) -> str:
    """Add a member on the Members page and return their ID from the table."""
    page.goto(f"{BASE_URL}/ui/members")
    page.get_by_label("Name").fill(name)
    page.get_by_label("Email").fill(f"{name.lower()}@example.com")
    page.get_by_role("button", name="Add Member").click()
    row = page.locator("tr", has=page.get_by_role("cell", name=name, exact=True))
    expect(row).to_have_count(1)
    return row.locator("td").nth(0).inner_text().strip()


def book_row(page: Page, title: str):
    return page.locator("tr", has=page.get_by_role("cell", name=title, exact=True))


def loan_row(page: Page, book_id: str, member_id: str):
    """Loans table row whose Book ID and Member ID columns match."""
    return page.locator(
        f"xpath=//tr[td[2][normalize-space()='{book_id}']"
        f" and td[3][normalize-space()='{member_id}']]"
    )


def check_out(page: Page, book_id: str, member_id: str):
    page.goto(f"{BASE_URL}/ui/loans")
    page.get_by_label("Book ID").fill(book_id)
    page.get_by_label("Member ID").fill(member_id)
    page.get_by_role("button", name="Check Out").click()
    expect(page).to_have_url(f"{BASE_URL}/ui/loans")


def test_check_out_then_return_book(page: Page):
    """Success: checking out lowers available copies; returning restores them."""
    title = unique("E2E Loan Book")
    book_id = add_book(page, title, copies=2)
    member_id = add_member(page, unique("E2EMember"))

    check_out(page, book_id, member_id)
    loan = loan_row(page, book_id, member_id)
    expect(loan).to_have_count(1)
    expect(loan.locator("td").nth(5)).to_have_text("-")
    expect(loan.get_by_role("button", name="Return")).to_be_visible()
    loan_date = loan.locator("td").nth(3).inner_text().strip()

    page.goto(f"{BASE_URL}/ui/books")
    expect(book_row(page, title).locator("td").nth(5)).to_have_text("1")

    page.goto(f"{BASE_URL}/ui/loans")
    loan.get_by_role("button", name="Return").click()
    expect(page).to_have_url(f"{BASE_URL}/ui/loans")
    expect(loan.locator("td").nth(5)).to_have_text(loan_date)
    expect(loan.get_by_role("button", name="Return")).to_have_count(0)

    page.goto(f"{BASE_URL}/ui/books")
    expect(book_row(page, title).locator("td").nth(5)).to_have_text("2")


def test_check_out_nonexistent_book_creates_no_loan(page: Page):
    """Boundary: a book ID that does not exist must not create a loan."""
    member_id = add_member(page, unique("E2EMember"))

    page.goto(f"{BASE_URL}/ui/loans")
    loans_before = page.locator("tr").count()

    check_out(page, NONEXISTENT_BOOK_ID, member_id)

    expect(loan_row(page, NONEXISTENT_BOOK_ID, member_id)).to_have_count(0)
    expect(page.locator("tr")).to_have_count(loans_before)