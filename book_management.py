# ____________________________________________________________________________________________________________________
# book managment functions Add, update, list and delete books
import sqlite3
from datetime import date
from contextlib import closing
from database import get_connection
from logger import logger


def add_book():
    """Add a new book to the library."""

    try:
        title = input("Title: ").strip()
        author = input("Author: ").strip()
        year = int(input("Year published: "))
        isbn = input("ISBN: ").strip()
        copies = int(input("Total copies: "))

        if not title or not author or not isbn:
            print("Title, author and ISBN are required.")
            return False

        if year < 1 or year > date.today().year:
            print("Invalid publication year.")
            return False

        if copies < 1:
            print("Total copies must be at least 1.")
            return False

        with closing(get_connection()) as conn:
            with conn:
                conn.execute(
                    """
                    INSERT INTO books (
                        title, author, year_published,
                        isbn, copies_total, copies_available
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """,
                    (title, author, year, isbn, copies, copies),
                )

        return True

    except ValueError:
        print("Please enter valid numerical values.")
        return False

    except sqlite3.IntegrityError:
        print("ISBN already exists or database constraint violated.")
        return False

    except sqlite3.Error:
        logger.exception("Failed to add book")
        print("A database error occurred.")
        return False


def list_books():
    """Display all books in the library."""

    try:
        with closing(get_connection()) as conn:
            books = conn.execute("""
                SELECT book_id, title, author,
                       copies_total, copies_available
                FROM books
                ORDER BY book_id
            """).fetchall()

        if not books:
            print("\nNo books found in the library.")
            return

        header = (
            f"{'ID':<4} | {'Title':<25} | "
            f"{'Author':<20} | {'Total':<7} | {'Available':<10}"
        )

        print("\n" + header)
        print("-" * len(header))

        for book in books:
            print(
                f"{book[0]:<4} | {book[1]:<25} | "
                f"{book[2]:<20} | {book[3]:<7} | {book[4]:<10}"
            )

        print("-" * len(header))

    except sqlite3.Error:
        logger.exception("Failed to list books")
        print("Unable to display books.")


def update_book():
    """Update an existing book while maintaining stock accuracy."""

    try:
        book_id = int(input("Enter Book ID to update: "))

        with closing(get_connection()) as conn:

            book = conn.execute(
                """
                SELECT title, author, year_published,
                       isbn, copies_total, copies_available
                FROM books
                WHERE book_id = ?
            """,
                (book_id,),
            ).fetchone()

            if book is None:
                print("Book not found.")
                return

            title, author, year, isbn, total, available = book

            print("\nPress Enter to keep the current value.\n")

            new_title = input(f"Title [{title}]: ").strip() or title
            new_author = input(f"Author [{author}]: ").strip() or author

            new_year = int(input(f"Year published [{year}]: ").strip() or year)

            new_isbn = input(f"ISBN [{isbn}]: ").strip() or isbn

            new_total = int(input(f"Total copies [{total}]: ").strip() or total)

            if new_year < 1 or new_year > date.today().year:
                print("Invalid publication year.")
                return

            if new_total < 1:
                print("Total copies must be at least 1.")
                return

            borrowed = total - available

            if new_total < borrowed:
                print(f"Cannot reduce stock below {borrowed} borrowed copies.")
                return

            new_available = new_total - borrowed

            with conn:
                conn.execute(
                    """
                    UPDATE books
                    SET title = ?,
                        author = ?,
                        year_published = ?,
                        isbn = ?,
                        copies_total = ?,
                        copies_available = ?
                    WHERE book_id = ?
                """,
                    (
                        new_title,
                        new_author,
                        new_year,
                        new_isbn,
                        new_total,
                        new_available,
                        book_id,
                    ),
                )

            print("Book updated successfully.")

    except ValueError:
        print("Please enter valid numerical values.")

    except sqlite3.IntegrityError:
        print("ISBN already exists or database constraint violated.")

    except sqlite3.Error:
        logger.exception("Failed to update book")
        print("A database error occurred.")


def delete_book():
    """Safely delete a book without damaging transaction history."""

    try:
        book_id = int(input("Enter Book ID to delete: "))

        with closing(get_connection()) as conn:

            book = conn.execute(
                """
                SELECT title
                FROM books
                WHERE book_id = ?
            """,
                (book_id,),
            ).fetchone()

            if book is None:
                print("Book not found.")
                return

            history = conn.execute(
                """
                SELECT COUNT(*)
                FROM transactions
                WHERE book_id = ?
            """,
                (book_id,),
            ).fetchone()[0]

            if history > 0:
                print("Cannot delete this book.")
                print("The book has existing borrowing history.")
                return

            confirm = input(f"Delete '{book[0]}'? (y/n): ").strip().lower()

            if confirm != "y":
                print("Deletion cancelled.")
                return

            with conn:
                cursor = conn.execute(
                    """
                    DELETE FROM books
                    WHERE book_id = ?
                """,
                    (book_id,),
                )

            if cursor.rowcount == 0:
                print("Book not found.")
            else:
                print("Book deleted successfully.")

    except ValueError:
        print("Please enter a valid Book ID.")

    except sqlite3.IntegrityError:
        print("Cannot delete a book with related records.")

    except sqlite3.Error:
        logger.exception("Failed to delete book")
        print("A database error occurred.")


def search_books():
    """Search books by title, author or ISBN."""

    keyword = input("\nEnter book title, author or ISBN: ").strip()

    if not keyword:
        print("Please enter a search keyword.")
        return

    try:
        with closing(get_connection()) as conn:
            pattern = f"%{keyword}%"

            books = conn.execute(
                """
                SELECT book_id, title, author, isbn,
                       copies_available, copies_total
                FROM books
                WHERE title LIKE ?
                   OR author LIKE ?
                   OR isbn LIKE ?
                ORDER BY title
            """,
                (pattern, pattern, pattern),
            ).fetchall()

        if not books:
            print("No matching books found.")
            return

        print(f"\n{len(books)} matching book(s) found.")
        print("-" * 55)

        for book in books:
            book_id, title, author, isbn, available, total = book

            print(f"Book ID: {book_id}")
            print(f"Title: {title}")
            print(f"Author: {author}")
            print(f"ISBN: {isbn}")
            print(f"Available copies: {available}/{total}")
            print("-" * 55)

    except sqlite3.Error:
        logger.exception("Failed to search books")
        print("Unable to search books.")
