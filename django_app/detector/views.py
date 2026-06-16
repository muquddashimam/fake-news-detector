"""
TruthLens – Django Views
"""

import json
import joblib
import numpy as np
from pathlib import Path
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.shortcuts import render

_model = None

def get_model():
    global _model
    if _model is None:
        model_path = getattr(settings, 'MODEL_PATH', None) or \
            Path(__file__).resolve().parent.parent.parent / 'model' / 'fake_news_model.pkl'
        _model = joblib.load(str(model_path))
        print(f"Model loaded from {model_path}")
    return _model

def compute_signals(text):
    words = text.strip().split()
    upper_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
    exclamations = text.count('!')
    questions = text.count('?')
    alarm_words = ['secret','shocking','exposed','cover-up','conspiracy','banned',
        'censored','suppressed','real truth','mainstream media','globalist',
        'depopulation','wake up','share before they delete']
    source_words = ['study','research','according','published','report',
        'journal','university','scientists','government','officials']
    text_lower = text.lower()
    alarm_count = sum(1 for w in alarm_words if w in text_lower)
    source_count = sum(1 for w in source_words if w in text_lower)
    return [
        {'name':'Word count','value':f'{len(words)} words','level':'warn' if len(words)<5 else 'neutral'},
        {'name':'All-caps ratio','value':f'{round(upper_ratio*100)}%','level':'warn' if upper_ratio>0.15 else 'ok'},
        {'name':'Exclamation marks','value':f'{exclamations} found','level':'warn' if exclamations>2 else 'ok'},
        {'name':'Alarm language','value':f'{alarm_count} detected' if alarm_count>0 else 'None found','level':'warn' if alarm_count>0 else 'ok'},
        {'name':'Source indicators','value':f'{source_count} found' if source_count>0 else 'None found','level':'ok' if source_count>0 else 'warn'},
        {'name':'Question marks','value':f'{questions} found','level':'warn' if questions>3 else 'neutral'},
    ]

def index(request):
    return render(request, 'index.html')

@csrf_exempt
@require_http_methods(['POST'])
def predict(request):
    try:
        body = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({'error': 'Request body must be valid JSON.'}, status=400)
    text = str(body.get('text', '')).strip()
    if not text:
        return JsonResponse({'error': 'The "text" field is required.'}, status=400)
    if len(text) < 10:
        return JsonResponse({'error': 'Text is too short (minimum 10 characters).'}, status=422)
    if len(text) > 5000:
        return JsonResponse({'error': 'Text is too long (maximum 5000 characters).'}, status=422)
    model = get_model()
    proba = model.predict_proba([text])[0]
    label = 'FAKE' if proba[1] > 0.5 else 'REAL'
    return JsonResponse({
        'label': label,
        'fake_probability': round(float(proba[1]), 4),
        'real_probability': round(float(proba[0]), 4),
        'confidence': round(float(max(proba)), 4),
        'signals': compute_signals(text),
        'model': 'TruthLens v1.0 (Django)',
    })

def health(request):
    return JsonResponse({'status': 'ok', 'server': 'django'})
