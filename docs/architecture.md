# Application Architecture

## Overview

The Library Management System follows a modular architecture that separates the user interface, application operations, database access, reporting and error logging.

## Module Responsibilities

| Module               | Responsibility                                |
| -------------------- | --------------------------------------------- |
| main.py              | Application entry point and menu navigation   |
| database.py          | Database connections and table initialisation |
| book_management.py   | Book CRUD operations and searching            |
| member_management.py | Member CRUD operations and validation         |
| transactions.py      | Borrowing, returning and fine calculation     |
| reports.py           | Library statistics                            |
| logger.py            | Centralised error logging                     |
| tests/               | Automated unit and integration tests          |

## Design Principles

### Separation of Concerns

Each module has a defined responsibility, reducing unnecessary dependencies and improving maintainability.

### DRY Principle

Reusable functions are used for database connections, menu headings, input pauses, validation and fine calculation.

### Data Integrity

SQLite constraints and foreign keys protect relational data. Parameterised queries reduce SQL injection risks.

### Transaction Management

Borrowing and returning involve multiple database operations. These operations are grouped into atomic transactions so that changes are committed together or rolled back when an error occurs.

### Error Handling

Expected errors are handled using validation and exception handling. Unexpected database errors are recorded using Python's logging module.

### Test Isolation

Integration tests redirect database connections to temporary SQLite databases, preventing modifications to existing library records.

## Limitations

The application currently uses a command-line interface and does not implement staff authentication, fine payment tracking or a graphical interface. It is intended as an educational software engineering project rather than a production-ready library platform.
