# Library Management System

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue)
![Tests](https://img.shields.io/badge/Tests-42-brightgreen)
![CI](https://github.com/elino-19/library-management-system/actions/workflows/tests.yml/badge.svg)
![License](https://img.shields.io/badge/License-MIT-green)

A modular, command-line Library Management System built using Python and SQLite. The application manages library inventory, member registrations, borrowing and returning operations, overdue fines, and statistical reporting.

Originally developed as an academic project during my Access to HE Diploma in Digital Technologies and Computer Science, the application was subsequently enhanced to improve reliability, maintainability, database integrity, and software testing.

## Features

### Book Management

- Add, update, delete and display books.
- Search by title, author or ISBN.
- Track total and available book copies.
- Prevent deletion of books with borrowing history.
- Validate inventory quantities.

### Member Management

- Register, update and delete members.
- Validate email addresses and phone numbers.
- Prevent duplicate email registrations.
- View individual borrowing history.

### Borrowing and Returning

- Automatic 14-day borrowing period.
- Automatic overdue fine calculation at £0.50 per day.
- Real-time inventory updates.
- Duplicate borrowing and returning prevention.
- Transaction rollback and database consistency.

### Reporting

- Overdue loan reports.
- Estimated overdue fines.
- Library inventory statistics.
- Active and completed loan counts.
- Inventory utilisation calculations.

### Reliability

- Parameterised SQL queries.
- Foreign key enforcement.
- Database integrity constraints.
- Centralised error logging.
- Input validation and exception handling.
- Automated unit and integration testing.

## Technologies

- Python
- SQLite
- SQL
- unittest
- unittest.mock
- Python Logging
- Git and GitHub

The application uses Python's standard library and does not require external dependencies.

## Getting Started

### Prerequisites

- Python 3.10 or later
- Git (optional)

The application was developed and tested using Python 3.14.

### Installation

Clone the repository:

```bash
git clone https://github.com/elino-19/library-management-system.git
cd library-management-system
```

Run the application:

```bash
python main.py
```

The SQLite database and required tables are created automatically on the first run.

## Application Preview

### Main Menu

![Main Menu](screenshots/main-menu.png)

### Book Search

![Book Search](screenshots/book-search.png)

### Library Statistics

![Library Statistics](screenshots/library-statistics.png)

### Overdue Loan Report

![Overdue Report](screenshots/overdue-report.png)

## Project Structure

```text
library-management-system/
├── main.py
├── database.py
├── book_management.py
├── member_management.py
├── transactions.py
├── logger.py
├── reports.py
├── tests/
├── screenshots/
├── docs/
├── README.md
├── LICENSE
└── .gitignore
```

## Database Design

The application uses a relational SQLite database containing three main tables:

- **Books:** Stores book details and inventory quantities.
- **Members:** Stores member information.
- **Transactions:** Records borrowing dates, due dates, returns and fines.

Foreign keys maintain relationships between books, members and transactions.

## Testing

The application has undergone 90 manual test cases and 42 automated tests.

| Test category          | Automated tests |
| ---------------------- | --------------: |
| Email validation       |               6 |
| Phone validation       |               7 |
| Fine calculation       |               8 |
| Database integrity     |               9 |
| Transaction operations |              12 |
| **Total**              |          **42** |

Run the automated test suite:

```bash
python -m unittest discover -s tests -v
```

Integration tests use isolated temporary SQLite databases to protect existing application records.

## Software Engineering Concepts

This project demonstrates practical experience with:

- Modular software architecture
- Relational database design
- CRUD operations
- SQL joins and aggregate functions
- ACID transaction atomicity
- Defensive programming
- Unit and integration testing
- Mocking and test isolation
- Error handling and logging
- Version control

## Documentation

- [Application Architecture](docs/architecture.md)
- [Database Design](docs/database.md)
- [Testing Documentation](docs/testing.md)

## Future Improvements

- Graphical user interface
- Staff authentication and role-based access
- Book reservation functionality
- CSV report exports
- Automated continuous integration
- Web-based library management interface

## Author

**Elias**

BSc Artificial Intelligence student at King's College London.

GitHub: [elino-19](https://github.com/elino-19)

## License

This project is licensed under the MIT License. See the LICENSE file for details.
