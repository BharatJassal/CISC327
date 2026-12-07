"""
File:        tests/e2e/test_a4_ivan.py
Author:      Ivan Lin (20483619), Group 9
Description: Assignment 4 E2E tests for Member A (Books page, /ui/books).
             1. Success: add a book through the form, check its row shows
                the right details, then delete it and check the row is gone.
             2. Boundary: try to add a book with 0 copies (form has min=1);
                the browser must block the submit and no book is created.
             Each test creates uniquely named data, so they don't depend
             on each other or on what's already in the in-memory store.
"""

from playwright.sync_api import Page, expect


def book_row(page: Page, text: str):
    return page.locator("table tr").filter(has_text=text)


def test_add_then_delete_book(page: Page, base, uid):
    title = f"E2E Book {uid}"
    page.goto(f"{base}/ui/books")
    expect(page.get_by_role("heading", name="Books", exact=True)).to_be_visible()

    page.get_by_label("Title").fill(title)
    page.get_by_label("Author").fill("Ivan Lin")
    page.get_by_label("ISBN").fill(f"978-{uid}")
    page.get_by_label("Total Copies").fill("3")
    page.get_by_role("button", name="Add Book").click()

    # New row appears with the entered values; total and available both 3
    row = book_row(page, title)
    expect(row).to_have_count(1)
    cells = row.locator("td")
    expect(cells.nth(2)).to_have_text("Ivan Lin")
    expect(cells.nth(3)).to_have_text(f"978-{uid}")
    expect(cells.nth(4)).to_have_text("3")
    expect(cells.nth(5)).to_have_text("3")

    row.get_by_role("button", name="Delete").click()
    expect(page).to_have_url(f"{base}/ui/books")
    expect(book_row(page, title)).to_have_count(0)


def test_add_book_with_zero_copies_is_blocked(page: Page, base, uid):
    title = f"Zero Copies {uid}"
    page.goto(f"{base}/ui/books")

    page.get_by_label("Title").fill(title)
    page.get_by_label("Author").fill("Boundary Tester")
    page.get_by_label("ISBN").fill(f"000-{uid}")
    copies = page.get_by_label("Total Copies")
    copies.fill("0")
    page.get_by_role("button", name="Add Book").click()

    # Browser validation rejects 0 (below min=1), so the field is invalid...
    assert copies.evaluate("el => el.validity.rangeUnderflow") is True
    # ...the typed values are still in the form (no page reload happened)...
    expect(page.get_by_label("Title")).to_have_value(title)
    # ...and no book was added to the table.
    page.reload()
    expect(book_row(page, title)).to_have_count(0)
