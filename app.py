import os
import time
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# --- DATABASE CONFIGURATION ---
# Checks if running on Render; if so, uses the persistent disk path
if os.environ.get('RENDER'):
    db_path = '/var/data/confessions.db'
    # Ensure the directory exists on the server
    if not os.path.exists('/var/data'):
        os.makedirs('/var/data', exist_ok=True)
else:
    # Standard local database for your computer
    db_path = 'confessions.db'

app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- DATABASE MODEL ---
class Confession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.String(250), nullable=False)
    likes = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# --- CONFIGURATION & FILTERS ---
BAD_WORDS = ['spam', 'offensive', 'badword'] # Update this list as needed
user_cooldowns = {}

# Create the database file and tables automatically
with app.app_context():
    db.create_all()

# --- ROUTES ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/confessions', methods=['GET'])
def get_confessions():
    # Fetch latest first (Instagram style)
    confessions = Confession.query.order_by(Confession.created_at.desc()).all()
    return jsonify([{
        'id': c.id,
        'message': c.message,
        'likes': c.likes,
        'created_at': c.created_at.strftime("%b %d, %I:%M %p")
    } for c in confessions])

@app.route('/confess', methods=['POST'])
def add_confession():
    data = request.json
    msg = data.get('message', '').strip()
    
    # Validation
    if not msg or len(msg) > 250:
        return jsonify({"error": "Confession must be 1-250 characters"}), 400
    
    # Simple bad-word filter
    if any(word in msg.lower() for word in BAD_WORDS):
        return jsonify({"error": "Keep it friendly! Offensive words detected."}), 400

    # Spam Protection: 10-second cooldown per IP address
    user_ip = request.remote_addr
    current_time = time.time()
    if user_ip in user_cooldowns and current_time - user_cooldowns[user_ip] < 10:
        return jsonify({"error": "Please wait 10 seconds between posts"}), 429
    
    new_post = Confession(message=msg)
    db.session.add(new_post)
    db.session.commit()
    user_cooldowns[user_ip] = current_time
    
    return jsonify({"success": True}), 201

@app.route('/like/<int:id>', methods=['POST'])
def like_confession(id):
    confession = Confession.query.get_or_404(id)
    confession.likes += 1
    db.session.commit()
    return jsonify({"likes": confession.likes})

if __name__ == '__main__':
    # Debug is True for your local computer, but should be False on Render
    app.run(debug=False)