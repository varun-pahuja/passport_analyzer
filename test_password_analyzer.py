import unittest
from password_analyzer import PasswordAnalyzer


class TestPasswordAnalyzer(unittest.TestCase):

    def setUp(self):
        self.analyzer = PasswordAnalyzer()

    # Length tests
    def test_short_password(self):
        result = self.analyzer.analyze('pass')
        self.assertFalse(result['checks']['length_ok'])

    def test_minimum_length_password(self):
        result = self.analyzer.analyze('password12')
        self.assertTrue(result['checks']['length_ok'])

    # Complexity tests
    def test_uppercase_detection(self):
        result = self.analyzer.analyze('Password')
        self.assertTrue(result['checks']['has_uppercase'])

    def test_lowercase_detection(self):
        result = self.analyzer.analyze('PASSWORD')
        self.assertFalse(result['checks']['has_lowercase'])

    def test_digit_detection(self):
        result = self.analyzer.analyze('Password123')
        self.assertTrue(result['checks']['has_digit'])

    def test_special_char_detection(self):
        result = self.analyzer.analyze('Password123!')
        self.assertTrue(result['checks']['has_special'])

    # Common password tests
    def test_common_password_detection(self):
        result = self.analyzer.analyze('password123')
        self.assertFalse(result['checks']['not_common'])

    def test_uncommon_password(self):
        result = self.analyzer.analyze('Xy#9mK2@pQ!')
        self.assertTrue(result['checks']['not_common'])

    # Pattern tests
    def test_sequential_pattern_detection(self):
        result = self.analyzer.analyze('Password123abc!')
        self.assertFalse(result['checks']['not_sequential'])

    def test_no_sequential_pattern(self):
        result = self.analyzer.analyze('PasswordXyZ9!')
        self.assertTrue(result['checks']['not_sequential'])

    def test_repeated_pattern_detection(self):
        result = self.analyzer.analyze('Passsword123!')
        self.assertFalse(result['checks']['not_repeated'])

    def test_no_repeated_pattern(self):
        result = self.analyzer.analyze('Password123!')
        self.assertTrue(result['checks']['not_repeated'])

    # Score tests
    def test_weak_password_score(self):
        result = self.analyzer.analyze('a')
        self.assertLess(result['score'], 60)
        self.assertEqual(result['strength'], 'Good')

    def test_strong_password_score(self):
        result = self.analyzer.analyze('SecurePass123!')
        self.assertGreaterEqual(result['score'], 60)
        self.assertIn(result['strength'], ['Strong', 'Very Strong'])

    def test_very_strong_password(self):
        result = self.analyzer.analyze('MyStr0ng!PasswdForTest#2024')
        self.assertEqual(result['strength'], 'Very Strong')

    # Password generation tests
    def test_generate_password_length(self):
        password = self.analyzer.generate_strong_password(16)
        self.assertEqual(len(password), 16)

    def test_generated_password_has_all_types(self):
        password = self.analyzer.generate_strong_password(16)
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in '!@#$%^&*' for c in password)
        
        self.assertTrue(has_upper)
        self.assertTrue(has_lower)
        self.assertTrue(has_digit)
        self.assertTrue(has_special)

    # Hash tests
    def test_password_hashing(self):
        password = 'TestPassword123!'
        hashed = self.analyzer.hash_password(password)
        self.assertNotEqual(password, hashed)
        self.assertTrue(self.analyzer.verify_password(password, hashed))

    def test_password_verification_failure(self):
        password = 'TestPassword123!'
        hashed = self.analyzer.hash_password(password)
        self.assertFalse(self.analyzer.verify_password('WrongPassword', hashed))

    # Reuse detection tests
    def test_password_reuse_detection(self):
        password = 'TestPassword123!'
        hashed = self.analyzer.hash_password(password)
        analyzer_with_history = PasswordAnalyzer(previous_hashes=[hashed])
        
        result = analyzer_with_history.analyze(password)
        self.assertFalse(result['checks']['not_reused'])

    def test_password_no_reuse(self):
        password1 = 'TestPassword123!'
        password2 = 'NewPassword456!'
        hashed = self.analyzer.hash_password(password1)
        analyzer_with_history = PasswordAnalyzer(previous_hashes=[hashed])
        
        result = analyzer_with_history.analyze(password2)
        self.assertTrue(result['checks']['not_reused'])

    # Feedback tests
    def test_feedback_not_empty_for_weak_password(self):
        result = self.analyzer.analyze('a')
        self.assertGreater(len(result['feedback']), 0)

    def test_feedback_positive_for_strong_password(self):
        result = self.analyzer.analyze('MySecureP#9xYzK')
        feedback_text = '\n'.join(result['feedback']).lower()
        self.assertIn('great', feedback_text)


if __name__ == '__main__':
    unittest.main()
