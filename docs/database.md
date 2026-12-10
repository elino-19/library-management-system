# Database Design

## Overview

The Library Management System uses SQLite as its relational database engine.

The database is automatically initialised by database.py and stored locally as library.db.

## Books Table

| Column           | Data type | Constraint                              |
| ---------------- | --------- | --------------------------------------- |
| book_id          | INTEGER   | Primary key, auto-increment             |
| title            | TEXT      | NOT NULL                                |
| author           | TEXT      | NOT NULL                                |
| year_published   | INTEGER   | Optional                                |
| isbn             | TEXT      | UNIQUE                                  |
| copies_total     | INTEGER   | NOT NULL, non-negative                  |
| copies_available | INTEGER   | NOT NULL, between zero and total copies |

## Members Table

| Column    | Data type | Constraint                   |
| --------- | --------- | ---------------------------- |
| member_id | INTEGER   | Primary key, auto-increment  |
| fname     | TEXT      | NOT NULL                     |
| lname     | TEXT      | NOT NULL                     |
| email     | TEXT      | Application-level validation |
| phone     | TEXT      | Application-level validation |
| join_date | TEXT      | NOT NULL                     |

## Transactions Table

| Column         | Data type | Constraint                  |
| -------------- | --------- | --------------------------- |
| transaction_id | INTEGER   | Primary key, auto-increment |
| book_id        | INTEGER   | Foreign key, NOT NULL       |
| member_id      | INTEGER   | Foreign key, NOT NULL       |
| borrow_date    | TEXT      | NOT NULL                    |
| due_date       | TEXT      | NOT NULL                    |
| return_date    | TEXT      | NULL for active loans       |
| fine           | REAL      | Default zero, non-negative  |

## Relationships

- Books to Transactions: One-to-many.
- Members to Transactions: One-to-many.
- Books and Members: Many-to-many through Transactions.

## Business Rules

- The standard borrowing period is 14 days.
- Overdue fines are calculated at £0.50 per day.
- Available stock cannot exceed total stock.
- Members cannot borrow the same book twice simultaneously.
- Books cannot be borrowed when no copies are available.
- Returning a book restores available stock.
- Books and members with transaction history cannot be deleted through the application.

## Data Protection

Foreign key enforcement is enabled for database connections.

Parameterized SQL queries are used for user-supplied values.

Borrowing and returning operations use database transactions to maintain consistency.

The runtime database is excluded from version control to avoid publishing personal or operational data.
