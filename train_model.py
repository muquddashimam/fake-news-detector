"""
train_model.py – Train TruthLens using the ISOT Fake News Dataset
Dataset: True.csv + Fake.csv  (place in ./dataset/ folder)
Run:     python train_model.py
Output:  model/fake_news_model.pkl
"""

import os
import joblib
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# Step 1: Load CSV files
print("Loading dataset...")

true_path = os.path.join('dataset', 'True.csv')
fake_path = os.path.join('dataset', 'Fake.csv')

if not os.path.exists(true_path) or not os.path.exists(fake_path):
    raise FileNotFoundError(
        "\nDataset not found!\n"
        "Place True.csv and Fake.csv inside the 'dataset/' folder.\n"
    )

true_df = pd.read_csv(true_path)
fake_df = pd.read_csv(fake_path)

print(f"  Real news articles : {len(true_df):,}")
print(f"  Fake news articles : {len(fake_df):,}")

# Step 2: Label the data  (0=Real, 1=Fake)
true_df['label'] = 0
fake_df['label'] = 1

# Step 3: Combine title + text for richer features
def combine_text(df):
    if 'title' in df.columns and 'text' in df.columns:
        return df['title'].fillna('') + ' ' + df['text'].fillna('')
    elif 'text' in df.columns:
        return df['text'].fillna('')
    else:
        return df.iloc[:, 0].fillna('')

true_df['content'] = combine_text(true_df)
fake_df['content'] = combine_text(fake_df)

# Step 4: Merge and shuffle
df = pd.concat([true_df[['content','label']], fake_df[['content','label']]])
df = df.sample(frac=1, random_state=42).reset_index(drop=True)
print(f"  Total articles     : {len(df):,}")

X = df['content']
y = df['label']

# Step 5: Train/test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"\nTraining on {len(X_train):,} articles, testing on {len(X_test):,}...")

# Step 6: Build pipeline
pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=50000,
        sublinear_tf=True,
        strip_accents='unicode',
        analyzer='word',
        token_pattern=r'\w{2,}',
        min_df=2,
    )),
    ('clf', LogisticRegression(
        C=1.0,
        max_iter=1000,
        solver='lbfgs',
        class_weight='balanced',
        n_jobs=-1,
    )),
])

# Step 7: Train
print("Training model...")
pipeline.fit(X_train, y_train)

# Step 8: Evaluate
y_pred   = pipeline.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"\n{'='*45}")
print(f"  Accuracy : {accuracy:.2%}")
print(f"{'='*45}")
print("\nDetailed report:")
print(classification_report(y_test, y_pred, target_names=['Real','Fake']))

# Step 9: Save
os.makedirs('model', exist_ok=True)
joblib.dump(pipeline, os.path.join('model', 'fake_news_model.pkl'))
print("✓ Model saved to model/fake_news_model.pkl")

# Step 10: Sanity check
tests = [
    ("Scientists publish peer-reviewed study confirming vaccine safety", "REAL"),
    ("SHOCKING: Government secretly poisoning water supply to control minds!!!", "FAKE"),
    ("Federal Reserve raises interest rates amid inflation concerns", "REAL"),
    ("EXPOSED: Bill Gates microchip vaccine depopulation agenda revealed", "FAKE"),
]
print("\nSanity checks:")
for text, expected in tests:
    proba = pipeline.predict_proba([text])[0]
    pred  = "FAKE" if proba[1] > 0.5 else "REAL"
    icon  = "✓" if pred == expected else "✗"
    print(f"  {icon} [{pred} {round(max(proba)*100)}%] {text[:55]}...")
