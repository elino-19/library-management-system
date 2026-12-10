# ______________________________________________________________________________________________________________________________________
# member managment functions used to add,update,display and delete members
import sqlite3
import re
from datetime import date
from contextlib import closing
from database import get_connection
from logger import logger


def valid_email(email):
    """Check the basic format of an email address."""
    return bool(re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ))


def valid_phone(phone):
    """Check the basic format of a phone number."""
    cleaned = re.sub(r"[\s()-]", "", phone)
    return bool(re.fullmatch(r"\+?[0-9]{7,15}", cleaned))

def add_member():
    """Register a new library member."""

    try:
        fname = input("First Name: ").strip()
        lname = input("Last Name: ").strip()
        email = input("Email: ").strip().lower()
        phone = input("Phone Number: ").strip()

        if not fname or not lname:
            print("First and last names are required.")
            return False

        if not valid_email(email):
            print("Invalid email address.")
            return False

        if not valid_phone(phone):
            print("Invalid phone number.")
            return False

        with closing(get_connection()) as conn:
            with conn:

                existing = conn.execute("""
                    SELECT member_id
                    FROM members
                    WHERE LOWER(email) = ?
                """, (email,)).fetchone()

                if existing:
                    print("Email address already registered.")
                    return False

                conn.execute("""
                    INSERT INTO members (
                        fname, lname, email, phone, join_date
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    fname, lname, email,
                    phone, date.today().isoformat()
                ))

        return True

    except sqlite3.Error:
        logger.exception("Failed to register member")
        print("A database error occurred.")
        return False
# list member function it use the same logic as list book


def list_member():
    """Display all registered library members."""

    try:
        with closing(get_connection()) as conn:
            members = conn.execute("""
                SELECT member_id, fname, lname,
                       email, phone, join_date
                FROM members
                ORDER BY member_id
            """).fetchall()

        if not members:
            print("\nNo registered members found.")
            return

        header = (
            f"{'ID':<4} | {'First Name':<15} | "
            f"{'Last Name':<15} | {'Email':<30} | "
            f"{'Phone':<18} | {'Join Date':<12}"
        )

        print("\n" + header)
        print("-" * len(header))

        for member in members:
            print(
                f"{member[0]:<4} | "
                f"{member[1]:<15} | "
                f"{member[2]:<15} | "
                f"{member[3] or 'N/A':<30} | "
                f"{member[4] or 'N/A':<18} | "
                f"{member[5]:<12}"
            )

        print("-" * len(header))

    except sqlite3.Error:
        logger.exception("Failed to list members")
        print("Unable to display members.")
# Sub-MENU: Book Management ---


def delete_member():
    """Safely delete a member without losing borrowing history."""

    try:
        member_id = int(input("Enter Member ID to delete: "))

        with closing(get_connection()) as conn:

            member = conn.execute("""
                SELECT fname, lname
                FROM members
                WHERE member_id = ?
            """, (member_id,)).fetchone()

            if member is None:
                print("Member not found.")
                return

            history = conn.execute("""
                SELECT COUNT(*)
                FROM transactions
                WHERE member_id = ?
            """, (member_id,)).fetchone()[0]

            if history > 0:
                print("Cannot delete this member.")
                print("The member has existing borrowing history.")
                return

            confirm = input(
                f"Delete {member[0]} {member[1]}? (y/n): "
            ).strip().lower()

            if confirm != "y":
                print("Deletion cancelled.")
                return

            with conn:
                cursor = conn.execute("""
                    DELETE FROM members
                    WHERE member_id = ?
                """, (member_id,))

            if cursor.rowcount == 0:
                print("Member not found.")
            else:
                print("Member deleted successfully.")

    except ValueError:
        print("Please enter a valid Member ID.")

    except sqlite3.IntegrityError:
        print("Cannot delete a member with related records.")

    except sqlite3.Error:
        logger.exception("Failed to delete member")
        print("A database error occurred.")


def view_borrowing_history():
    """Display a member's borrowing and return history."""

    try:
        member_id = int(input("Enter Member ID: "))

        with closing(get_connection()) as conn:

            member = conn.execute("""
                SELECT fname, lname
                FROM members
                WHERE member_id = ?
            """, (member_id,)).fetchone()

            if member is None:
                print("Member not found.")
                return

            records = conn.execute("""
                SELECT b.title, t.borrow_date,
                       t.due_date, t.return_date, t.fine
                FROM transactions t
                JOIN books b ON t.book_id = b.book_id
                WHERE t.member_id = ?
                ORDER BY t.borrow_date DESC
            """, (member_id,)).fetchall()

        print(f"\nBorrowing history: {member[0]} {member[1]}")

        if not records:
            print("No borrowing history found.")
            return

        header = (
            f"{'Title':<25} | {'Borrowed':<12} | "
            f"{'Due':<12} | {'Returned':<12} | {'Fine':<10}"
        )

        print(header)
        print("-" * len(header))

        for record in records:
            returned = record[3] or "Not returned"
            fine = record[4] or 0

            print(
                f"{record[0]:<25} | "
                f"{record[1]:<12} | "
                f"{record[2]:<12} | "
                f"{returned:<12} | "
                f"£{fine:.2f}"
            )

        print("-" * len(header))

    except ValueError:
        print("Please enter a valid Member ID.")

    except sqlite3.Error:
        logger.exception("Failed to display borrowing history")
        print("Unable to display borrowing history.")
def update_member():
    """Update an existing member's personal information."""

    try:
        member_id = int(input("Enter Member ID to update: "))

        with closing(get_connection()) as conn:

            member = conn.execute("""
                SELECT fname, lname, email, phone
                FROM members
                WHERE member_id = ?
            """, (member_id,)).fetchone()

            if member is None:
                print("Member not found.")
                return

            fname, lname, email, phone = member

            print("\nPress Enter to keep the current value.\n")

            new_fname = input(
                f"First Name [{fname}]: "
            ).strip() or fname

            new_lname = input(
                f"Last Name [{lname}]: "
            ).strip() or lname

            new_email = input(
                f"Email [{email}]: "
            ).strip().lower() or email

            new_phone = input(
                f"Phone [{phone}]: "
            ).strip() or phone

            if not new_email or not valid_email(new_email):
                print("Invalid email address.")
                return

            if not new_phone or not valid_phone(new_phone):
                print("Invalid phone number.")
                return

            with conn:

                existing = conn.execute("""
                    SELECT member_id
                    FROM members
                    WHERE LOWER(email) = ?
                    AND member_id != ?
                """, (new_email.lower(), member_id)).fetchone()

                if existing:
                    print("Email address already registered.")
                    return

                conn.execute("""
                    UPDATE members
                    SET fname = ?,
                        lname = ?,
                        email = ?,
                        phone = ?
                    WHERE member_id = ?
                """, (
                    new_fname, new_lname,
                    new_email.lower(), new_phone, member_id
                ))

            print("Member updated successfully.")

    except ValueError:
        print("Please enter a valid Member ID.")

    except sqlite3.Error:
        logger.exception("Failed to update member")
        print("A database error occurred.")