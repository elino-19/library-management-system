import unittest
from datetime import date, timedelta

from transactions import calculate_fine


class TestFineCalculation(unittest.TestCase):

    def setUp(self):
        self.due_date = date(2026, 12, 10)

    def test_early_return(self):
        returned = self.due_date - timedelta(days=5)
        self.assertEqual(calculate_fine(self.due_date, returned), 0.0)

    def test_return_on_due_date(self):
        self.assertEqual(calculate_fine(self.due_date, self.due_date), 0.0)

    def test_one_day_overdue(self):
        returned = self.due_date + timedelta(days=1)
        self.assertEqual(calculate_fine(self.due_date, returned), 0.50)

    def test_five_days_overdue(self):
        returned = self.due_date + timedelta(days=5)
        self.assertEqual(calculate_fine(self.due_date, returned), 2.50)

    def test_fourteen_days_overdue(self):
        returned = self.due_date + timedelta(days=14)
        self.assertEqual(calculate_fine(self.due_date, returned), 7.00)

    def test_thirty_days_overdue(self):
        returned = self.due_date + timedelta(days=30)
        self.assertEqual(calculate_fine(self.due_date, returned), 15.00)

    def test_year_boundary(self):
        self.assertEqual(calculate_fine(date(2026, 12, 31), date(2027, 1, 2)), 1.00)

    def test_leap_year(self):
        self.assertEqual(calculate_fine(date(2028, 2, 28), date(2028, 3, 1)), 1.00)


if __name__ == "__main__":
    unittest.main()
