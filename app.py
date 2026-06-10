from flask import Flask, render_template, request, jsonify
from models import db, User, PasswordHistory
from password_analyzer import PasswordAnalyzer
import os

app = Flask(__name__)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///password_analyzer.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db.init_app(app)

# Create tables
with app.app_context():
    db.create_all()


@app.route('/')
def index():
    """Main page with password analyzer form"""
    return render_template('index.html')


@app.route('/api/analyze', methods=['POST'])
def analyze_password():
    """API endpoint to analyze password strength"""
    data = request.get_json()
    password = data.get('password', '')
    username = data.get('username', '')

    if not password:
        return jsonify({'error': 'Password is required'}), 400

    # Get previous password hashes if username provided
    previous_hashes = []
    if username:
        user = User.query.filter_by(username=username).first()
        if user:
            previous_hashes = [ph.password_hash for ph in user.password_histories]

    # Analyze password
    analyzer = PasswordAnalyzer(previous_hashes=previous_hashes)
    result = analyzer.analyze(password)

    return jsonify(result)


@app.route('/api/suggest', methods=['POST'])
def suggest_password():
    """API endpoint to generate a strong password suggestion"""
    data = request.get_json()
    length = data.get('length', 16)
    length = min(max(length, 8), 32)  # Clamp between 8-32

    analyzer = PasswordAnalyzer()
    suggestion = analyzer.generate_strong_password(length)

    return jsonify({'password': suggestion})


@app.route('/api/register', methods=['POST'])
def register_user():
    """Register a new user"""
    data = request.get_json()
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')

    if not all([username, email, password]):
        return jsonify({'error': 'Username, email, and password are required'}), 400

    # Check if user exists
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username already exists'}), 409

    # Validate password
    analyzer = PasswordAnalyzer()
    analysis = analyzer.analyze(password)
    if analysis['score'] < 40:
        return jsonify({
            'error': 'Password is too weak',
            'feedback': analysis['feedback']
        }), 400

    try:
        # Create user
        user = User(username=username, email=email)
        db.session.add(user)
        db.session.flush()

        # Store password hash
        password_hash = analyzer.hash_password(password)
        history = PasswordHistory(user_id=user.id, password_hash=password_hash)
        db.session.add(history)
        db.session.commit()

        return jsonify({'message': 'User registered successfully'}), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/change-password', methods=['POST'])
def change_password():
    """Change password for existing user"""
    data = request.get_json()
    username = data.get('username', '').strip()
    old_password = data.get('old_password', '')
    new_password = data.get('new_password', '')

    if not all([username, old_password, new_password]):
        return jsonify({'error': 'All fields are required'}), 400

    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'error': 'User not found'}), 404

    # Verify old password
    analyzer = PasswordAnalyzer()
    latest_hash = user.password_histories[-1].password_hash if user.password_histories else None
    if not latest_hash or not analyzer.verify_password(old_password, latest_hash):
        return jsonify({'error': 'Invalid old password'}), 401

    # Validate new password
    analysis = analyzer.analyze(new_password)
    if analysis['score'] < 40:
        return jsonify({
            'error': 'New password is too weak',
            'feedback': analysis['feedback']
        }), 400

    # Check against all previous passwords
    for history in user.password_histories:
        if analyzer.verify_password(new_password, history.password_hash):
            return jsonify({'error': 'Cannot reuse previous passwords'}), 400

    try:
        # Add new password to history
        password_hash = analyzer.hash_password(new_password)
        history = PasswordHistory(user_id=user.id, password_hash=password_hash)
        db.session.add(history)
        db.session.commit()

        return jsonify({'message': 'Password changed successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/password-history/<username>', methods=['GET'])
def get_password_history(username):
    """Get password change history for a user"""
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'error': 'User not found'}), 404

    history = [
        {
            'id': ph.id,
            'created_at': ph.created_at.isoformat()
        }
        for ph in user.password_histories
    ]

    return jsonify({
        'username': username,
        'history_count': len(history),
        'history': history
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
