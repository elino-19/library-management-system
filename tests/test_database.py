import unittest
import sqlite3
import tempfile

from pathlib import Path
from unittest.mock import patch
from contextlib import closing

from database import get_connection, create_tables


class TestDatabase(unittest.TestCase):

    def setUp(self):
        # Create a temporary database
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.db_path = Path(self.temp_dir.name) / "test_library.db"

        # Redirect database connections
        self.patcher = patch("database.DB_NAME", self.db_path)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

        create_tables()

    def test_database_created(self):
        self.assertTrue(self.db_path.exists())

    def test_tables_created(self):
        with closing(get_connection()) as conn:
            tables = conn.execute("""
                SELECT name FROM sqlite_master
                WHERE type = 'table'
            """).fetchall()

        names = {table[0] for table in tables}

        self.assertTrue({"books", "members", "transactions"}.issubset(names))

    def test_foreign_keys_enabled(self):
        with closing(get_connection()) as conn:
            result = conn.execute("PRAGMA foreign_keys").fetchone()

        self.assertEqual(result[0], 1)

    def test_database_integrity(self):
        with closing(get_connection()) as conn:
            result = conn.execute("PRAGMA integrity_check").fetchone()

        self.assertEqual(result[0], "ok")

    def test_invalid_foreign_key(self):
        with closing(get_connection()) as conn:
            with self.assertRaises(sqlite3.IntegrityError):
                with conn:
                    conn.execute("""
                        INSERT INTO transactions (
                            book_id, member_id,
                            borrow_date, due_date
                        )
                        VALUES (999, 999, '2026-12-10', '2026-12-24')
                    """)

    def test_negative_stock(self):
        with closing(get_connection()) as conn:
            with self.assertRaises(sqlite3.IntegrityError):
                with conn:
                    conn.execute("""
                        INSERT INTO books (
                            title, author,
                            copies_total, copies_available
                        )
                        VALUES ('Test Book', 'Test Author', -1, -1)
                    """)

    def test_available_exceeds_total(self):
        with closing(get_connection()) as conn:
            with self.assertRaises(sqlite3.IntegrityError):
                with conn:
                    conn.execute("""
                        INSERT INTO books (
                            title, author,
                            copies_total, copies_available
                        )
                        VALUES ('Test Book', 'Test Author', 2, 5)
                    """)

    def test_duplicate_isbn(self):
        with closing(get_connection()) as conn:
            with conn:
                conn.execute("""
                    INSERT INTO books (
                        title, author, isbn,
                        copies_total, copies_available
                    )
                    VALUES ('Book A', 'Author A', '123456', 1, 1)
                """)

            with self.assertRaises(sqlite3.IntegrityError):
                with conn:
                    conn.execute("""
                        INSERT INTO books (
                            title, author, isbn,
                            copies_total, copies_available
                        )
                        VALUES ('Book B', 'Author B', '123456', 1, 1)
                    """)

    def test_transaction_rollback(self):
        with closing(get_connection()) as conn:
            with self.assertRaises(RuntimeError):
                with conn:
                    conn.execute("""
                        INSERT INTO books (
                            title, author,
                            copies_total, copies_available
                        )
                        VALUES ('Test Book', 'Test Author', 1, 1)
                    """)

                    raise RuntimeError("Simulated failure")

            count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]

        self.assertEqual(count, 0)


if __name__ == "__main__":
    unittest.main()
