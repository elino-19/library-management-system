import unittest

from member_management import valid_email, valid_phone


class TestEmailValidation(unittest.TestCase):

    def test_valid_email(self):
        self.assertTrue(valid_email("alex@example.com"))

    def test_missing_at_symbol(self):
        self.assertFalse(valid_email("alexexample.com"))

    def test_missing_domain(self):
        self.assertFalse(valid_email("alex@"))

    def test_empty_email(self):
        self.assertFalse(valid_email(""))

    def test_email_with_spaces(self):
        self.assertFalse(valid_email("alex smith@example.com"))

    def test_missing_domain_extension(self):
        self.assertFalse(valid_email("alex@example"))


class TestPhoneValidation(unittest.TestCase):

    def test_valid_uk_phone(self):
        self.assertTrue(valid_phone("07700900123"))

    def test_international_phone(self):
        self.assertTrue(valid_phone("+447700900123"))

    def test_phone_with_spaces(self):
        self.assertTrue(valid_phone("07700 900123"))

    def test_phone_with_letters(self):
        self.assertFalse(valid_phone("07700abc123"))

    def test_short_phone(self):
        self.assertFalse(valid_phone("123"))

    def test_empty_phone(self):
        self.assertFalse(valid_phone(""))

    def test_long_phone(self):
        self.assertFalse(valid_phone("1234567890123456"))


if __name__ == "__main__":
    unittest.main()
