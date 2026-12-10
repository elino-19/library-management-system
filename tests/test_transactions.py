import unittest
import tempfile

from pathlib import Path
from datetime import date, timedelta
from unittest.mock import patch
from contextlib import closing

from database import get_connection, create_tables
from transactions import borrow_book, return_book


class TestTransactions(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.db_path = Path(self.temp_dir.name) / "test_library.db"

        self.patcher = patch("database.DB_NAME", self.db_path)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

        create_tables()

        # Insert fictional test records
        with closing(get_connection()) as conn:
            with conn:
                conn.execute("""
                    INSERT INTO books (
                        title, author, isbn,
                        copies_total, copies_available
                    )
                    VALUES (
                        'Python Basics', 'Test Author',
                        '9781234567890', 1, 1
                    )
                """)

                conn.executemany(
                    """
                    INSERT INTO members (
                        fname, lname, email, phone, join_date
                    )
                    VALUES (?, ?, ?, ?, ?)
                """,
                    [
                        (
                            "Alex",
                            "Morgan",
                            "alex@example.com",
                            "07700900123",
                            date.today().isoformat(),
                        ),
                        (
                            "Sarah",
                            "Smith",
                            "sarah@example.com",
                            "07700900456",
                            date.today().isoformat(),
                        ),
                    ],
                )

    def borrow(self, book_id="1", member_id="1"):
        with patch("builtins.input", side_effect=[book_id, member_id]):
            with patch("builtins.print"):
                borrow_book()

    def return_loan(self, isbn="9781234567890", member_id="1"):
        with patch("builtins.input", side_effect=[isbn, member_id]):
            with patch("builtins.print"):
                return_book()

    def available_stock(self):
        with closing(get_connection()) as conn:
            return conn.execute("""
                SELECT copies_available
                FROM books
                WHERE book_id = 1
            """).fetchone()[0]

    def active_loans(self):
        with closing(get_connection()) as conn:
            return conn.execute("""
                SELECT COUNT(*)
                FROM transactions
                WHERE return_date IS NULL
            """).fetchone()[0]

    def test_successful_borrow(self):
        self.borrow()

        self.assertEqual(self.available_stock(), 0)
        self.assertEqual(self.active_loans(), 1)

    def test_due_date(self):
        self.borrow()

        with closing(get_connection()) as conn:
            due = conn.execute("""
                SELECT due_date FROM transactions
            """).fetchone()[0]

        expected = date.today() + timedelta(days=14)

        self.assertEqual(due, expected.isoformat())

    def test_duplicate_borrow(self):
        self.borrow()
        self.borrow()

        self.assertEqual(self.active_loans(), 1)
        self.assertEqual(self.available_stock(), 0)

    def test_unavailable_stock(self):
        self.borrow(member_id="1")
        self.borrow(member_id="2")

        self.assertEqual(self.active_loans(), 1)
        self.assertEqual(self.available_stock(), 0)

    def test_invalid_member(self):
        self.borrow(member_id="999")

        self.assertEqual(self.active_loans(), 0)
        self.assertEqual(self.available_stock(), 1)

    def test_invalid_book(self):
        self.borrow(book_id="999")

        self.assertEqual(self.active_loans(), 0)
        self.assertEqual(self.available_stock(), 1)

    def test_invalid_input(self):
        self.borrow(book_id="abc")

        self.assertEqual(self.active_loans(), 0)
        self.assertEqual(self.available_stock(), 1)

    def test_successful_return(self):
        self.borrow()
        self.return_loan()

        self.assertEqual(self.available_stock(), 1)
        self.assertEqual(self.active_loans(), 0)

    def test_duplicate_return(self):
        self.borrow()
        self.return_loan()
        self.return_loan()

        self.assertEqual(self.available_stock(), 1)
        self.assertEqual(self.active_loans(), 0)

    def test_wrong_member_return(self):
        self.borrow(member_id="1")
        self.return_loan(member_id="2")

        self.assertEqual(self.active_loans(), 1)
        self.assertEqual(self.available_stock(), 0)

    def test_invalid_isbn_return(self):
        self.borrow()
        self.return_loan(isbn="invalid")

        self.assertEqual(self.active_loans(), 1)
        self.assertEqual(self.available_stock(), 0)

    def test_overdue_fine_saved(self):
        self.borrow()

        borrow_date = date.today() - timedelta(days=19)
        due_date = date.today() - timedelta(days=5)

        with closing(get_connection()) as conn:
            with conn:
                conn.execute(
                    """
                    UPDATE transactions
                    SET borrow_date = ?, due_date = ?
                """,
                    (borrow_date.isoformat(), due_date.isoformat()),
                )

        self.return_loan()

        with closing(get_connection()) as conn:
            fine, returned = conn.execute("""
                SELECT fine, return_date
                FROM transactions
            """).fetchone()

        self.assertEqual(fine, 2.50)
        self.assertEqual(returned, date.today().isoformat())
        self.assertEqual(self.available_stock(), 1)
        self.assertEqual(self.active_loans(), 0)


if __name__ == "__main__":
    unittest.main()
