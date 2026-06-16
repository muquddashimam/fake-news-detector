"""
TruthLens – Flask Backend
Run: python app.py  →  http://localhost:5000
"""

import os
import joblib
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, '..', 'frontend')
MODEL_PATH   = os.path.join(BASE_DIR, '..', 'model', 'fake_news_model.pkl')

app = Flask(
    __name__,
    template_folder=os.path.join(FRONTEND_DIR, 'templates'),
    static_folder=os.path.join(FRONTEND_DIR, 'static'),
)
CORS(app)   # allow all origins in dev

# ── Load model ──────────────────────────────────────────────────────────────
try:
    model = joblib.load(MODEL_PATH)
    print(f"✓ Model loaded from {MODEL_PATH}")
except FileNotFoundError:
    raise RuntimeError(f"Model not found at {MODEL_PATH}. Run train_model.py first.")


# ── Helpers ─────────────────────────────────────────────────────────────────
def compute_signals(text):
    words        = text.strip().split()
    upper_ratio  = sum(1 for c in text if c.isupper()) / max(len(text), 1)
    exclamations = text.count('!')
    questions    = text.count('?')
    alarm_words  = ['secret','shocking','exposed','cover-up','conspiracy','banned',
                    'censored','suppressed','real truth','mainstream media',
                    'globalist','depopulation','wake up','share before']
    source_words = ['study','research','according','published','report',
                    'journal','university','scientists','government','officials']
    text_lower   = text.lower()
    alarm_count  = sum(1 for w in alarm_words if w in text_lower)
    source_count = sum(1 for w in source_words if w in text_lower)

    return [
        {'name':'Word count',       'value':f'{len(words)} words',             'level':'warn' if len(words)<5 else 'neutral'},
        {'name':'All-caps ratio',   'value':f'{round(upper_ratio*100)}%',      'level':'warn' if upper_ratio>0.15 else 'ok'},
        {'name':'Exclamation marks','value':f'{exclamations} found',           'level':'warn' if exclamations>2 else 'ok'},
        {'name':'Alarm language',   'value':f'{alarm_count} detected' if alarm_count else 'None found','level':'warn' if alarm_count else 'ok'},
        {'name':'Source indicators','value':f'{source_count} found' if source_count else 'None found','level':'ok' if source_count else 'warn'},
        {'name':'Question marks',   'value':f'{questions} found',              'level':'warn' if questions>3 else 'neutral'},
    ]


# ── Routes ───────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/predict', methods=['POST', 'OPTIONS'])
def predict():
    if request.method == 'OPTIONS':
        return '', 204

    data = request.get_json(force=True, silent=True)
    if not data or 'text' not in data:
        return jsonify({'error': 'Request body must be JSON with a "text" field.'}), 400

    text = str(data['text']).strip()
    if len(text) < 10:
        return jsonify({'error': 'Text is too short (minimum 10 characters).'}), 422
    if len(text) > 5000:
        return jsonify({'error': 'Text is too long (maximum 5000 characters).'}), 422

    proba = model.predict_proba([text])[0]
    label = 'FAKE' if proba[1] > 0.5 else 'REAL'

    return jsonify({
        'label':            label,
        'fake_probability': round(float(proba[1]), 4),
        'real_probability': round(float(proba[0]), 4),
        'confidence':       round(float(max(proba)), 4),
        'signals':          compute_signals(text),
        'model':            'TruthLens v1.0 (Flask)',
    })


@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'server': 'flask'})


if __name__ == '__main__':
    print("🔍 TruthLens Flask server → http://localhost:5000")
    app.run(debug=True, port=5000)
