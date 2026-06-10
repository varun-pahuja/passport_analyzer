# Password Strength Analyzer

A comprehensive Flask web application that evaluates password strength in real-time, provides suggestions for improvement, and maintains a secure password history to prevent password reuse.

## Features

### 🔍 Password Strength Analysis
- **Length Check**: Validates minimum length requirements (8+ chars, 12+ recommended)
- **Complexity Analysis**: 
  - Uppercase letters (A-Z)
  - Lowercase letters (a-z)
  - Numbers (0-9)
  - Special characters (!@#$%^&*)
- **Pattern Detection**: Identifies sequential and repeated character patterns
- **Common Password Detection**: Flags commonly-used weak passwords
- **Reuse Prevention**: Checks against previous passwords

### 💡 Smart Suggestions
- Real-time visual feedback with strength indicator
- Detailed checklist of requirements
- Actionable improvement suggestions
- One-click password generation

### 🔐 Password History
- Secure password hashing with bcrypt
- Prevents reuse of old passwords
- User account management with email verification

### 🎨 User-Friendly Interface
- Responsive web design (mobile & desktop)
- Real-time strength visualization
- Tab-based interface for analyzer, registration, and password changes
- Copy-to-clipboard functionality

## Installation

### Prerequisites
- Python 3.7+
- pip (Python package manager)

### Setup

1. **Clone or download the project**
```bash
cd password-analyzer
```

2. **Create a virtual environment** (recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python app.py
```

5. **Access the application**
Open your browser and navigate to: `http://localhost:5000`

## Usage

### Quick Password Analysis
1. Go to the "Analyzer" tab
2. Enter a password in the input field
3. Click "Analyze Password" to see strength assessment
4. Review the requirements checklist and suggestions
5. Click "Suggest Strong Password" for auto-generated secure password

### User Registration
1. Navigate to the "Register" tab
2. Enter username, email, and desired password
3. System validates password strength (must score ≥ 40/100)
4. Click "Register" to create account

### Change Password
1. Go to the "Change Password" tab
2. Enter username and current password
3. Enter new password (must be different from all previous passwords)
4. New password must also meet strength requirements
5. Click "Change Password" to update

## API Endpoints

### POST `/api/analyze`
Analyzes a password and returns strength assessment.

**Request:**
```json
{
  "password": "MyPassword123!",
  "username": "john_doe"  // optional
}
```

**Response:**
```json
{
  "score": 85,
  "strength": "Very Strong",
  "feedback": ["Great password! This is very strong."],
  "checks": {
    "length_ok": true,
    "has_uppercase": true,
    "has_lowercase": true,
    "has_digit": true,
    "has_special": true,
    "not_common": true,
    "not_sequential": true,
    "not_repeated": true,
    "not_reused": true
  }
}
```

### POST `/api/suggest`
Generates a random strong password.

**Request:**
```json
{
  "length": 16  // optional, default: 16
}
```

**Response:**
```json
{
  "password": "aB3#xYzK9$mNpQr!"
}
```

### POST `/api/register`
Registers a new user.

**Request:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "MyPassword123!"
}
```

**Response:** (Success - 201)
```json
{
  "message": "User registered successfully"
}
```

### POST `/api/change-password`
Changes password for existing user.

**Request:**
```json
{
  "username": "john_doe",
  "old_password": "OldPassword123!",
  "new_password": "NewPassword456!"
}
```

**Response:** (Success - 200)
```json
{
  "message": "Password changed successfully"
}
```

### GET `/api/password-history/<username>`
Retrieves password change history for a user.

**Response:**
```json
{
  "username": "john_doe",
  "history_count": 3,
  "history": [
    {"id": 1, "created_at": "2024-01-15T10:30:00"},
    {"id": 2, "created_at": "2024-02-20T14:45:00"},
    {"id": 3, "created_at": "2024-03-10T09:15:00"}
  ]
}
```

## Password Strength Scoring

The tool uses a 100-point scoring system:

| Score | Strength | Requirements |
|-------|----------|--------------|
| 0-19 | Weak | Missing multiple complexity requirements |
| 20-39 | Fair | Basic requirements partially met |
| 40-59 | Good | Most requirements met |
| 60-79 | Strong | All requirements met |
| 80-100 | Very Strong | Excellent length, variety, and uniqueness |

### Scoring Breakdown:
- **Length (40 points max)**
  - 8+ characters: 20 points
  - 12+ characters: +10 points
  - 16+ characters: +10 points

- **Complexity (30 points max)**
  - Uppercase: 15 points
  - Lowercase: 15 points
  - Digits: 15 points
  - Special characters: 15 points

- **Uniqueness (30 points max)**
  - Not in common passwords list: 15 points
  - No sequential patterns: 5 points
  - No repeated characters: 3 points
  - Not previously used: 2 points
  - No reuse detected: 5 points

## Testing

Run the test suite:
```bash
python -m unittest test_password_analyzer.py -v
```

Test coverage includes:
- Password length validation
- Character complexity detection
- Pattern recognition (sequential, repeated)
- Common password detection
- Password hashing and verification
- Password reuse detection
- Score calculation
- Strength level determination
- Feedback generation
- Password generation

## Security Features

1. **Bcrypt Hashing**: Passwords are hashed using bcrypt with 12 rounds (slow, secure)
2. **Reuse Prevention**: Previous passwords are stored as hashes for comparison
3. **Input Validation**: All inputs are validated before processing
4. **SQL Injection Protection**: Uses SQLAlchemy ORM with parameterized queries
5. **No Plain Text Storage**: Passwords never stored in plain text
6. **CORS Ready**: Can be extended for cross-origin requests

## Database Schema

### users table
- `id` (Integer, Primary Key)
- `username` (String, Unique)
- `email` (String, Unique)
- `created_at` (DateTime)

### password_history table
- `id` (Integer, Primary Key)
- `user_id` (Integer, Foreign Key)
- `password_hash` (String)
- `created_at` (DateTime)

## Deployment

### Using Gunicorn (Production)
```bash
pip install gunicorn
gunicorn app:app --bind 0.0.0.0:5000
```

### Using Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:5000"]
```

## File Structure
```
password-analyzer/
├── app.py                          # Flask application & routes
├── password_analyzer.py            # Core password analysis logic
├── models.py                       # Database models
├── requirements.txt                # Python dependencies
├── test_password_analyzer.py       # Unit tests
├── README.md                       # This file
├── templates/
│   └── index.html                  # Web interface
└── static/
    ├── style.css                   # Styling
    └── script.js                   # JavaScript functionality
```

## Customization

### Change Minimum Password Length
Edit `password_analyzer.py`, line 13:
```python
def __init__(self, min_length: int = 8, previous_hashes: List[str] = None):
```

### Add More Common Passwords
Edit the `COMMON_PASSWORDS` set in `password_analyzer.py` (lines 8-13)

### Adjust Scoring Weights
Modify the `_calculate_score()` method in `password_analyzer.py`

### Customize UI Colors
Edit `static/style.css`, update the color variables

## Troubleshooting

**Port 5000 already in use:**
```bash
python app.py --port 5001
```

**Database locked error:**
Delete `password_analyzer.db` and restart

**Import errors:**
```bash
pip install -r requirements.txt --upgrade
```

## Performance Considerations

- Bcrypt hashing is intentionally slow (12 rounds) for security
- For high-traffic applications, consider using Redis for caching common passwords
- Password history queries are O(n), consider pagination for large histories
- SQLite works well for < 10k users; use PostgreSQL for larger scales

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or suggestions:
1. Check this README for common solutions
2. Review the API documentation
3. Check test cases for usage examples
4. Examine application logs for error messages

## Roadmap

Future enhancements:
- [ ] Two-factor authentication
- [ ] Password strength history tracking
- [ ] Breach database integration (Have I Been Pwned API)
- [ ] Multi-language support
- [ ] Dark mode UI
- [ ] Password expiration policies
- [ ] Strength requirements customization per organization

---

**Happy password analyzing! 🔐**
