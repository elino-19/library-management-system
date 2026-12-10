import sqlite3
from datetime import date
from contextlib import closing
from database import get_connection
from logger import logger


def library_statistics():
    """Display library inventory and borrowing statistics."""

    today = date.today().isoformat()

    try:
        with closing(get_connection()) as conn:
            total_titles, total_copies, available_copies = conn.execute("""
                SELECT COUNT(*),
                       COALESCE(SUM(copies_total), 0),
                       COALESCE(SUM(copies_available), 0)
                FROM books
            """).fetchone()

            total_members = conn.execute("""
                SELECT COUNT(*) FROM members
            """).fetchone()[0]

            active_loans = conn.execute("""
                SELECT COUNT(*)
                FROM transactions
                WHERE return_date IS NULL
            """).fetchone()[0]

            overdue_loans = conn.execute(
                """
                SELECT COUNT(*)
                FROM transactions
                WHERE return_date IS NULL
                  AND due_date < ?
            """,
                (today,),
            ).fetchone()[0]

            completed_loans = conn.execute("""
                SELECT COUNT(*)
                FROM transactions
                WHERE return_date IS NOT NULL
            """).fetchone()[0]

            total_fines = conn.execute("""
                SELECT COALESCE(SUM(fine), 0)
                FROM transactions
                WHERE return_date IS NOT NULL
            """).fetchone()[0]

        utilisation = active_loans / total_copies * 100 if total_copies > 0 else 0

        print("\n" + "=" * 55)
        print("LIBRARY STATISTICS".center(55))
        print("=" * 55)

        print(f"Unique book titles:       {total_titles}")
        print(f"Total book copies:        {total_copies}")
        print(f"Available copies:         {available_copies}")
        print(f"Registered members:       {total_members}")
        print(f"Active loans:             {active_loans}")
        print(f"Overdue loans:            {overdue_loans}")
        print(f"Completed loans:          {completed_loans}")
        print(f"Total recorded fines:     £{total_fines:.2f}")
        print(f"Inventory utilisation:    {utilisation:.1f}%")

        print("=" * 55)

    except sqlite3.Error:
        logger.exception("Failed to generate library statistics")
        print("Unable to generate library statistics.")
