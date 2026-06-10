#!/usr/bin/env python3
"""
Example script showing how to use the PasswordAnalyzer module directly.
This can be used as a standalone tool without the Flask web interface.
"""

from password_analyzer import PasswordAnalyzer


def example_basic_analysis():
    """Example 1: Basic password analysis"""
    print("=" * 60)
    print("EXAMPLE 1: Basic Password Analysis")
    print("=" * 60)
    
    analyzer = PasswordAnalyzer()
    
    test_passwords = [
        'password',
        'MyPassword123',
        'Secure#Pass123!@#2024',
        '123456',
    ]
    
    for pwd in test_passwords:
        result = analyzer.analyze(pwd)
        print(f"\nPassword: {pwd}")
        print(f"Score: {result['score']}/100")
        print(f"Strength: {result['strength']}")
        print(f"Feedback: {', '.join(result['feedback'])}")
    

def example_password_generation():
    """Example 2: Generate strong passwords"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Generate Strong Passwords")
    print("=" * 60)
    
    analyzer = PasswordAnalyzer()
    
    for length in [12, 16, 20]:
        password = analyzer.generate_strong_password(length)
        result = analyzer.analyze(password)
        print(f"\nGenerated ({length} chars): {password}")
        print(f"Score: {result['score']}/100 - {result['strength']}")


def example_password_hashing():
    """Example 3: Hash and verify passwords"""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Password Hashing & Verification")
    print("=" * 60)
    
    analyzer = PasswordAnalyzer()
    
    original_password = "MySecurePassword123!"
    print(f"\nOriginal Password: {original_password}")
    
    # Hash the password
    hashed = analyzer.hash_password(original_password)
    print(f"Hashed: {hashed}")
    
    # Verify correct password
    is_correct = analyzer.verify_password(original_password, hashed)
    print(f"Verify Correct Password: {is_correct}")
    
    # Verify incorrect password
    is_correct = analyzer.verify_password("WrongPassword", hashed)
    print(f"Verify Wrong Password: {is_correct}")


def example_reuse_detection():
    """Example 4: Detect password reuse"""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Password Reuse Detection")
    print("=" * 60)
    
    # Simulate password history
    old_passwords = [
        "OldPassword123!",
        "PreviousPass456!",
        "AncientPass789!"
    ]
    
    # Hash the old passwords (simulate database storage)
    analyzer = PasswordAnalyzer()
    hashed_passwords = [analyzer.hash_password(pwd) for pwd in old_passwords]
    
    # Create analyzer with history
    checker = PasswordAnalyzer(previous_hashes=hashed_passwords)
    
    # Test with previously used password
    print("\nTesting password reuse detection:")
    result1 = checker.analyze("OldPassword123!")
    print(f"Trying 'OldPassword123!' (previously used)")
    print(f"Not Reused: {result1['checks']['not_reused']} ✓")
    
    # Test with new password
    result2 = checker.analyze("BrandNewPassword123!")
    print(f"\nTrying 'BrandNewPassword123!' (new)")
    print(f"Not Reused: {result2['checks']['not_reused']} ✓")


def example_detailed_analysis():
    """Example 5: Detailed requirement analysis"""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Detailed Requirement Analysis")
    print("=" * 60)
    
    analyzer = PasswordAnalyzer()
    password = "MyP@ssw0rd"
    result = analyzer.analyze(password)
    
    print(f"\nPassword: {password}")
    print(f"\nRequirements:")
    requirements = [
        ('Sufficient Length (8+)', 'length_ok'),
        ('Uppercase Letters (A-Z)', 'has_uppercase'),
        ('Lowercase Letters (a-z)', 'has_lowercase'),
        ('Numbers (0-9)', 'has_digit'),
        ('Special Characters (!@#$)', 'has_special'),
        ('Not a Common Password', 'not_common'),
        ('No Sequential Patterns', 'not_sequential'),
        ('No Repeated Characters', 'not_repeated'),
        ('Not Previously Used', 'not_reused'),
    ]
    
    for label, check_key in requirements:
        status = "✓" if result['checks'][check_key] else "✗"
        print(f"  {status} {label}")
    
    print(f"\nOverall Score: {result['score']}/100")
    print(f"Strength: {result['strength']}")


def example_batch_analysis():
    """Example 6: Batch analyze multiple passwords"""
    print("\n" + "=" * 60)
    print("EXAMPLE 6: Batch Password Analysis")
    print("=" * 60)
    
    analyzer = PasswordAnalyzer()
    
    passwords = {
        "John": "John2024!",
        "Sarah": "SarahSecure#456",
        "Mike": "password123",
        "Emma": "Em#@9mK2xY!5zQ",
    }
    
    print("\nUser Password Strength Report:\n")
    print(f"{'Username':<15} {'Password':<20} {'Score':<8} {'Strength':<15}")
    print("-" * 60)
    
    for username, password in passwords.items():
        result = analyzer.analyze(password)
        print(f"{username:<15} {password:<20} {result['score']:<8} {result['strength']:<15}")


if __name__ == "__main__":
    # Run all examples
    example_basic_analysis()
    example_password_generation()
    example_password_hashing()
    example_reuse_detection()
    example_detailed_analysis()
    example_batch_analysis()
    
    print("\n" + "=" * 60)
    print("All examples completed!")
    print("=" * 60)
