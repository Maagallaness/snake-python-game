from flask import Flask, render_template, jsonify, request
import json
import os
from datetime import datetime

app = Flask(__name__)
SCORES_FILE = 'scores.json'

# Initialize scores file if it doesn't exist
if not os.path.exists(SCORES_FILE):
    with open(SCORES_FILE, 'w') as f:
        json.dump([], f)

@app.route('/')
def home():
    """Home page - Menu"""
    return render_template('home.html')

@app.route('/play')
def play():
    """Game page"""
    return render_template('game.html')

@app.route('/api/scores', methods=['GET'])
def get_scores():
    """Get top 10 scores"""
    try:
        with open(SCORES_FILE, 'r') as f:
            scores = json.load(f)
        # Sort by score descending, take top 10
        scores = sorted(scores, key=lambda x: x['score'], reverse=True)[:10]
        return jsonify(scores)
    except:
        return jsonify([])

@app.route('/api/scores', methods=['POST'])
def save_score():
    """Save a new score - overwrites if same name exists with lower score"""
    data = request.get_json()
    
    if not data or 'name' not in data or 'score' not in data:
        return jsonify({'error': 'Invalid data'}), 400
    
    # Clean name (max 20 chars)
    name = data['name'].strip()[:20]
    if not name:
        name = "Anonymous"
    
    new_score = int(data['score'])
    
    # Load existing scores
    try:
        with open(SCORES_FILE, 'r') as f:
            scores = json.load(f)
    except:
        scores = []
    
    # Check if player already exists
    existing_player = None
    for i, entry in enumerate(scores):
        if entry['name'].lower() == name.lower():  # Case insensitive comparison
            existing_player = i
            break
    
    if existing_player is not None:
        # Player exists - only update if new score is higher
        if new_score > scores[existing_player]['score']:
            scores[existing_player]['score'] = new_score
            scores[existing_player]['date'] = datetime.now().strftime('%Y-%m-%d %H:%M')
            message = "New high score!"
            is_new_record = True
        else:
            message = "Previous score was higher"
            is_new_record = False
    else:
        # New player - add to list
        scores.append({
            'name': name,
            'score': new_score,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M')
        })
        message = "New player added!"
        is_new_record = True
    
    # Sort and keep top 50
    scores = sorted(scores, key=lambda x: x['score'], reverse=True)[:50]
    
    # Save back to file
    with open(SCORES_FILE, 'w') as f:
        json.dump(scores, f, indent=2)
    
    # Calculate rank
    sorted_scores = sorted(scores, key=lambda x: x['score'], reverse=True)
    rank = next((i for i, s in enumerate(sorted_scores, 1) if s['name'].lower() == name.lower() and 
s['score'] == new_score), len(scores))
    
    return jsonify({
        'success': True, 
        'rank': rank,
        'message': message,
        'is_new_record': is_new_record
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)