# _____________________________________________________________________________________
# transaction borrow and retrn book
import sqlite3
from datetime import date, timedelta
from contextlib import closing
from database import get_connection
from book_management import list_books
from member_management import list_member
from logger import logger

LOAN_PERIOD = 14
DAILY_FINE = 0.50


def borrow_book():
    """Borrow a book and update available stock."""

    list_books()
    list_member()

    try:
        book_id = int(input("\nEnter Book ID: "))
        member_id = int(input("Enter Member ID: "))

        with closing(get_connection()) as conn:
            with conn:
                conn.execute("BEGIN IMMEDIATE")

                # Check whether the member exists
                member = conn.execute(
                    """
                    SELECT fname, lname
                    FROM members
                    WHERE member_id = ?
                """,
                    (member_id,),
                ).fetchone()

                if member is None:
                    print("Member not found.")
                    return

                # Check whether the book exists
                book = conn.execute(
                    """
                    SELECT title, copies_available
                    FROM books
                    WHERE book_id = ?
                """,
                    (book_id,),
                ).fetchone()

                if book is None:
                    print("Book not found.")
                    return

                title, available = book

                # Prevent duplicate active loans
                existing = conn.execute(
                    """
                    SELECT transaction_id
                    FROM transactions
                    WHERE book_id = ?
                    AND member_id = ?
                    AND return_date IS NULL
                """,
                    (book_id, member_id),
                ).fetchone()

                if existing:
                    print("This member already has this book borrowed.")
                    return

                # Check stock availability
                if available <= 0:
                    print("No copies available.")
                    return

                # Calculate borrowing dates
                borrow_date = date.today()
                due_date = borrow_date + timedelta(days=LOAN_PERIOD)

                # Create borrowing transaction
                conn.execute(
                    """
                    INSERT INTO transactions (
                        book_id, member_id,
                        borrow_date, due_date
                    )
                    VALUES (?, ?, ?, ?)
                """,
                    (book_id, member_id, borrow_date.isoformat(), due_date.isoformat()),
                )

                # Reduce available stock
                conn.execute(
                    """
                    UPDATE books
                    SET copies_available = copies_available - 1
                    WHERE book_id = ?
                """,
                    (book_id,),
                )

        print("\nBook borrowed successfully.")
        print(f"Book: {title}")
        print(f"Member: {member[0]} {member[1]}")
        print(f"Borrow date: {borrow_date}")
        print(f"Due date: {due_date}")

    except ValueError:
        print("Please enter valid numerical IDs.")

    except sqlite3.Error:
        logger.exception("Failed to borrow book")
        print("Unable to complete borrowing transaction.")


def calculate_fine(due_date, return_date):
    """Calculate the fine for an overdue book."""

    overdue_days = max(0, (return_date - due_date).days)

    return overdue_days * DAILY_FINE


# return book


def return_book():
    """Return a borrowed book and calculate overdue fines."""

    try:
        isbn = input("Enter Book ISBN: ").strip()
        member_id = int(input("Enter Member ID: "))

        with closing(get_connection()) as conn:
            with conn:
                conn.execute("BEGIN IMMEDIATE")

                # Validate member
                member = conn.execute(
                    """
                    SELECT fname, lname
                    FROM members
                    WHERE member_id = ?
                """,
                    (member_id,),
                ).fetchone()

                if member is None:
                    print("Member not found.")
                    return

                # Find the book
                book = conn.execute(
                    """
                    SELECT book_id, title
                    FROM books
                    WHERE isbn = ?
                """,
                    (isbn,),
                ).fetchone()

                if book is None:
                    print("Book not found.")
                    return

                book_id, title = book

                # Find the active borrowing transaction
                transaction = conn.execute(
                    """
                    SELECT transaction_id, due_date
                    FROM transactions
                    WHERE book_id = ?
                    AND member_id = ?
                    AND return_date IS NULL
                    ORDER BY borrow_date ASC
                    LIMIT 1
                """,
                    (book_id, member_id),
                ).fetchone()

                if transaction is None:
                    print("No active loan found for this member and book.")
                    return

                transaction_id, due_date_str = transaction

                due_date = date.fromisoformat(due_date_str)
                return_date = date.today()

                # Calculate overdue fine
                fine = calculate_fine(due_date, return_date)

                # Complete the transaction
                conn.execute(
                    """
                    UPDATE transactions
                    SET return_date = ?, fine = ?
                    WHERE transaction_id = ?
                """,
                    (return_date.isoformat(), fine, transaction_id),
                )

                # Restore available stock
                conn.execute(
                    """
                    UPDATE books
                    SET copies_available = copies_available + 1
                    WHERE book_id = ?
                """,
                    (book_id,),
                )

        print("\nBook returned successfully.")
        print(f"Book: {title}")
        print(f"Member: {member[0]} {member[1]}")
        print(f"Due date: {due_date}")
        print(f"Return date: {return_date}")
        print(f"Overdue fine: £{fine:.2f}")

    except ValueError:
        print("Invalid numerical input or date.")

    except sqlite3.Error:
        logger.exception("Failed to return book")
        print("Unable to complete return transaction.")


def view_overdue_loans():
    """Display all overdue active loans."""

    today = date.today()

    try:
        with closing(get_connection()) as conn:
            loans = conn.execute(
                """
                SELECT t.transaction_id,
                       b.title,
                       m.fname,
                       m.lname,
                       m.email,
                       t.borrow_date,
                       t.due_date
                FROM transactions t
                JOIN books b
                    ON t.book_id = b.book_id
                JOIN members m
                    ON t.member_id = m.member_id
                WHERE t.return_date IS NULL
                  AND t.due_date < ?
                ORDER BY t.due_date ASC
            """,
                (today.isoformat(),),
            ).fetchall()

        if not loans:
            print("\nNo overdue loans found.")
            return

        total_fines = 0.0

        print(f"\nOverdue loans: {len(loans)}")
        print("=" * 55)

        for loan in loans:
            transaction_id, title, fname, lname, email, borrowed, due = loan

            due_date = date.fromisoformat(due)
            overdue_days = (today - due_date).days
            fine = calculate_fine(due_date, today)

            total_fines += fine

            print(f"Transaction ID: {transaction_id}")
            print(f"Book: {title}")
            print(f"Member: {fname} {lname}")
            print(f"Email: {email}")
            print(f"Borrow date: {borrowed}")
            print(f"Due date: {due}")
            print(f"Days overdue: {overdue_days}")
            print(f"Estimated fine: £{fine:.2f}")
            print("-" * 55)

        print(f"Total estimated fines: £{total_fines:.2f}")

    except (sqlite3.Error, ValueError):
        logger.exception("Failed to generate overdue report")
        print("Unable to generate overdue report.")
