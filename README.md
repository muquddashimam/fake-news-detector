# TruthLens – Fake News Detector

A full-stack fake news detection application with a shared frontend and two interchangeable backend implementations: **Flask** and **Django**.

```
fake-news-detector/
├── model/                      # Saved ML model
│   └── fake_news_model.pkl
├── frontend/                   # Shared HTML/CSS/JS (served by either backend)
│   ├── templates/
│   │   └── index.html
│   └── static/
│       ├── css/style.css
│       └── js/app.js
├── flask_app/                  # Flask backend
│   ├── app.py
│   └── requirements.txt
├── django_app/                 # Django backend
│   ├── truthlens/              # Django project
│   │   ├── settings.py
│   │   └── urls.py
│   ├── detector/               # Django app
│   │   └── views.py
│   ├── manage.py
│   └── requirements.txt
└── train_model.py              # Model training script
```

---

## Quick Start

### 1. Install dependencies

```bash
pip install flask django scikit-learn joblib numpy
```

### 2. Train the model

```bash
cd fake-news-detector
python train_model.py
# → model/fake_news_model.pkl is created
```

### 3a. Run with Flask

```bash
cd flask_app
python app.py
# → http://localhost:5000
```

### 3b. Run with Django

```bash
cd django_app
python manage.py runserver 8000
# → http://localhost:8000
```

---

## API Reference

Both backends expose the same REST API:

### `POST /api/predict`

**Request:**
```json
{ "text": "Scientists confirm vaccine shows 95% effectiveness in trials" }
```

**Response:**
```json
{
  "label": "REAL",
  "real_probability": 0.8731,
  "fake_probability": 0.1269,
  "confidence": 0.8731,
  "signals": [
    { "name": "Word count",       "value": "9 words",    "level": "neutral" },
    { "name": "All-caps ratio",   "value": "2%",         "level": "ok"      },
    { "name": "Exclamation marks","value": "0 found",    "level": "ok"      },
    { "name": "Alarm language",   "value": "None found", "level": "ok"      },
    { "name": "Source indicators","value": "2 found",    "level": "ok"      },
    { "name": "Question marks",   "value": "0 found",    "level": "neutral" }
  ],
  "model": "TruthLens v1.0 (Flask)"
}
```

### `GET /api/health`

Returns `{ "status": "ok", "server": "flask" | "django" }`.

---

## How It Works

| Stage | Detail |
|-------|--------|
| **TF-IDF vectorisation** | Converts text into weighted unigram + bigram features |
| **Logistic regression** | Calibrated classifier trained on real vs. fake headlines |
| **Linguistic signals** | Rule-based heuristics: caps ratio, alarm words, source indicators |
| **Confidence score** | `max(real_prob, fake_prob)` — tells you how certain the model is |

---

## Improving Accuracy

This project ships with a small demo dataset. For production-level accuracy, replace `train_model.py` training data with a real dataset:

- **LIAR** – 12.8k labelled statements from PolitiFact
- **ISOT Fake News Dataset** – 44k articles (University of Victoria)
- **FakeNewsNet** – PolitiFact + GossipCop with social context

Then re-run `python train_model.py` — the backends load the model automatically on next restart.

---

## Notes

- The model is intentionally simple (TF-IDF + Logistic Regression) for transparency and speed.
- For production: add CSRF protection in Django, use `gunicorn`/`waitress`, and store the model on cloud storage.
- Always verify important news through multiple trusted sources regardless of model output.
