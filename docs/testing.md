# Testing Documentation

## Testing Strategy

The Library Management System was tested using manual functional testing, automated unit testing and automated integration testing.

## Testing Results

| Testing method                | Passed test cases |
| ----------------------------- | ----------------: |
| Manual functional testing     |                90 |
| Automated unit testing        |                21 |
| Automated integration testing |                21 |
| **Total**                     |           **132** |

## Automated Test Suite

| Test file            |  Tests | Result     |
| -------------------- | -----: | ---------- |
| test_validation.py   |     13 | Passed     |
| test_fines.py        |      8 | Passed     |
| test_database.py     |      9 | Passed     |
| test_transactions.py |     12 | Passed     |
| **Total**            | **42** | **Passed** |

## Unit Testing

Unit tests verify email validation, phone validation and overdue fine calculation.

Test cases include valid inputs, invalid inputs, empty values, boundary conditions, leap years and year transitions.

## Database Integration Testing

Database tests verify:

- Automatic database creation
- Table initialisation
- Foreign key enforcement
- Database integrity
- Invalid foreign key rejection
- Negative stock rejection
- Inventory constraints
- Unique ISBN enforcement
- Transaction rollback

## Transaction Integration Testing

Transaction tests verify:

- Successful borrowing and returning
- Due date calculation
- Duplicate borrowing prevention
- Unavailable stock prevention
- Invalid book and member IDs
- Invalid numerical inputs
- Duplicate return prevention
- Incorrect member returns
- Invalid ISBN handling
- Overdue fine persistence

## Test Isolation

Each integration test uses a temporary SQLite database.

Python's unittest.mock module redirects the database path and simulates terminal inputs. Temporary databases are automatically removed after testing.

Existing application records remain unchanged.

## Running Tests

Execute the following command from the project directory:

```bash
python -m unittest discover -s tests -v
```

Expected result:

```text
Ran 42 tests

OK
```

## Testing Environment

- Operating system: Windows
- Python: 3.14
- Database: SQLite
- Testing framework: unittest

## Limitations

Passing all test cases does not guarantee complete code coverage or the absence of defects. Additional automated tests for reporting, book management, member management and concurrent database operations could further improve reliability.
