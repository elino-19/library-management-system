import os
from reports import library_statistics
from database import create_tables

from book_management import add_book, list_books, update_book, delete_book, search_books
from member_management import (
    add_member,
    list_member,
    update_member,
    delete_member,
    view_borrowing_history,
)

from transactions import borrow_book, return_book, view_overdue_loans
from logger import logger

# used to import functions from database.py


def clear_screen():
    """Clear the terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    """Pause the application until the user presses Enter."""
    input("\nPress Enter to continue...")


def display_header(title):
    """Display a consistent menu heading."""
    print("=" * 55)
    print(title.center(55))
    print("=" * 55)


# ________________________________________________________________________________________
# sub-menu for book managment used to select the approprate oprtaion


def book_management():
    """Display the book management menu."""

    while True:
        clear_screen()
        display_header("BOOK MANAGEMENT")

        print("1. Add New Book")
        print("2. Update Existing Book")
        print("3. Delete Book")
        print("4. Display All Books")
        print("5. Search Books")
        print("0. Back to Main Menu")
        print("=" * 55)

        choice = input("Select an option (0-5): ").strip()

        if choice == "1":
            if add_book():
                print("Book added successfully.")
            else:
                print("Failed to add book.")

        elif choice == "2":
            list_books()
            update_book()

        elif choice == "3":
            list_books()
            delete_book()

        elif choice == "4":
            list_books()

        elif choice == "5":
            search_books()

        elif choice == "0":
            break

        else:
            print("Invalid option. Please try again.")

        pause()


# __________________________________________________________________________________________________________________________________________
# sub-menu for Member Management


def member_management():
    """Display the member management menu."""

    while True:
        clear_screen()
        display_header("MEMBER MANAGEMENT")

        print("1. Register New Member")
        print("2. Update Member Details")
        print("3. Delete Member")
        print("4. Display All Members")
        print("5. View Borrowing History")
        print("0. Back to Main Menu")
        print("=" * 55)

        choice = input("Select an option (0-5): ").strip()

        if choice == "1":
            if add_member():
                print("Member registered successfully.")
            else:
                print("Failed to register member.")

        elif choice == "2":
            list_member()
            update_member()

        elif choice == "3":
            list_member()
            delete_member()

        elif choice == "4":
            list_member()

        elif choice == "5":
            list_member()
            view_borrowing_history()

        elif choice == "0":
            break

        else:
            print("Invalid option. Please try again.")

        pause()


def reports_menu():
    """Display the reporting menu."""

    while True:
        clear_screen()
        display_header("LIBRARY REPORTS")

        print("1. Library Statistics")
        print("2. Overdue Loans")
        print("0. Back to Main Menu")
        print("=" * 55)

        choice = input("Select an option (0-2): ").strip()

        if choice == "1":
            library_statistics()

        elif choice == "2":
            view_overdue_loans()

        elif choice == "0":
            break

        else:
            print("Invalid option. Please try again.")

        pause()


# ____________________________________________________________________________________________________________________________________
# ___ MAIN MENU ---


def main_menu():
    """Display the main application menu."""

    while True:
        clear_screen()
        display_header("LIBRARY MANAGEMENT SYSTEM")

        print("1. Borrow a Book")
        print("2. Return a Book")
        print("3. Book Management")
        print("4. Member Management")
        print("5. Library Reports")
        print("0. Exit Application")
        print("=" * 55)

        choice = input("Select an option (0-5): ").strip()

        if choice == "1":
            borrow_book()
            pause()

        elif choice == "2":
            return_book()
            pause()

        elif choice == "3":
            book_management()

        elif choice == "4":
            member_management()

        elif choice == "5":
            reports_menu()

        elif choice == "0":
            print("\nThank you for using the Library Management System.")
            print("Goodbye!")
            break

        else:
            print("Invalid option. Please enter a number from 0 to 5.")
            pause()


# --- Start Program ---
if __name__ == "__main__":
    try:
        create_tables()
        main_menu()

    except (KeyboardInterrupt, EOFError):
        print("\nApplication closed. Goodbye!")

    except Exception:
        logger.exception("Unexpected application error")
        print("\nAn unexpected error occurred.")
        print("Please check the error log for details.")
