import re
import string
import secrets
import bcrypt
from typing import Dict, List, Tuple

# Common weak passwords (sample list, can be expanded)
COMMON_PASSWORDS = {
    'password', '123456', '12345678', 'qwerty', 'abc123',
    'password123', '111111', '1234567', 'dragon', 'admin',
    'letmein', 'welcome', 'monkey', '1234567890', 'password1'
}


class PasswordAnalyzer:
    def __init__(self, min_length: int = 8, previous_hashes: List[str] = None):
        self.min_length = min_length
        self.previous_hashes = previous_hashes or []

    def analyze(self, password: str) -> Dict:
        """
        Comprehensive password analysis.
        
        Returns dict with:
        - score: 0-100
        - strength: 'Weak', 'Fair', 'Good', 'Strong', 'Very Strong'
        - feedback: list of improvement suggestions
        - checks: dict of passed/failed checks
        """
        if not password:
            return {
                'score': 0,
                'strength': 'Empty',
                'feedback': ['Password is required'],
                'checks': {}
            }

        checks = {
            'length_ok': len(password) >= self.min_length,
            'has_uppercase': bool(re.search(r'[A-Z]', password)),
            'has_lowercase': bool(re.search(r'[a-z]', password)),
            'has_digit': bool(re.search(r'\d', password)),
            'has_special': bool(re.search(r'[!@#$%^&*()_+\-=\[\]{};:,.<>?]', password)),
            'not_common': password.lower() not in COMMON_PASSWORDS,
            'not_sequential': not self._has_sequential_chars(password),
            'not_repeated': not self._has_repeated_patterns(password),
        }

        # Check for password reuse
        checks['not_reused'] = not self._check_password_reuse(password)

        # Calculate score
        score = self._calculate_score(password, checks)

        # Determine strength level
        strength = self._get_strength_level(score)

        # Generate feedback
        feedback = self._generate_feedback(checks, len(password))

        return {
            'score': score,
            'strength': strength,
            'feedback': feedback,
            'checks': checks
        }

    def _has_sequential_chars(self, password: str) -> bool:
        """Check for sequential characters like 'abc', '123'"""
        for i in range(len(password) - 2):
            if (ord(password[i]) + 1 == ord(password[i + 1]) and
                ord(password[i + 1]) + 1 == ord(password[i + 2])):
                return True
        return False

    def _has_repeated_patterns(self, password: str) -> bool:
        """Check for repeated character patterns like 'aaa', '111'"""
        return bool(re.search(r'(.)\1{2,}', password))

    def _check_password_reuse(self, password: str) -> bool:
        """Check if password matches any previous hashes"""
        for prev_hash in self.previous_hashes:
            if bcrypt.checkpw(password.encode('utf-8'), prev_hash.encode('utf-8')):
                return True
        return False

    def _calculate_score(self, password: str, checks: Dict) -> int:
        """Calculate password strength score 0-100"""
        score = 0

        # Base score from length
        length = len(password)
        if length >= 8:
            score += 20
        if length >= 12:
            score += 10
        if length >= 16:
            score += 10

        # Complexity scoring
        complexity_points = sum([
            checks['has_uppercase'] * 15,
            checks['has_lowercase'] * 15,
            checks['has_digit'] * 15,
            checks['has_special'] * 15,
        ])
        score += min(complexity_points, 30)  # Cap at 30

        # Uniqueness checks
        if checks['not_common']:
            score += 15
        if checks['not_sequential']:
            score += 5
        if checks['not_repeated']:
            score += 3
        if checks['not_reused']:
            score += 2

        return min(score, 100)

    def _get_strength_level(self, score: int) -> str:
        """Convert score to strength level"""
        if score >= 80:
            return 'Very Strong'
        elif score >= 60:
            return 'Strong'
        elif score >= 40:
            return 'Good'
        elif score >= 20:
            return 'Fair'
        else:
            return 'Weak'

    def _generate_feedback(self, checks: Dict, length: int) -> List[str]:
        """Generate actionable feedback"""
        feedback = []

        if length < 8:
            feedback.append('Use at least 8 characters (12+ is better)')
        elif length < 12:
            feedback.append('Consider using 12+ characters for stronger security')

        if not checks['has_uppercase']:
            feedback.append('Add uppercase letters (A-Z)')
        if not checks['has_lowercase']:
            feedback.append('Add lowercase letters (a-z)')
        if not checks['has_digit']:
            feedback.append('Add numbers (0-9)')
        if not checks['has_special']:
            feedback.append('Add special characters (!@#$%^&*)')

        if not checks['not_common']:
            feedback.append('This is a commonly used password - choose something unique')
        if not checks['not_sequential']:
            feedback.append('Avoid sequential characters like abc or 123')
        if not checks['not_repeated']:
            feedback.append('Avoid repeating characters like aaa or 111')
        if not checks['not_reused']:
            feedback.append('This password has been used before - create a new one')

        if not feedback:
            feedback = ['Great password! This is very strong.']

        return feedback

    def generate_strong_password(self, length: int = 16) -> str:
        """Generate a random strong password"""
        charset = string.ascii_letters + string.digits + '!@#$%^&*'
        password = ''.join(secrets.choice(charset) for _ in range(length))
        
        # Ensure all character types are present
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in '!@#$%^&*' for c in password)

        # If missing any type, replace random positions
        if not has_upper:
            password = password[:-4] + secrets.choice(string.ascii_uppercase) + password[-3:]
        if not has_lower:
            password = password[:-3] + secrets.choice(string.ascii_lowercase) + password[-2:]
        if not has_digit:
            password = password[:-2] + secrets.choice(string.digits) + password[-1:]
        if not has_special:
            password = password[:-1] + secrets.choice('!@#$%^&*')

        return password

    def hash_password(self, password: str) -> str:
        """Hash a password using bcrypt"""
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    def verify_password(self, password: str, hashed: str) -> bool:
        """Verify a password against its hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
