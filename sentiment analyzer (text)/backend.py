import pandas as pd
import numpy as np
import pickle
import os
import sys

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report

from imblearn.over_sampling import SMOTE

# ===================== FIX: Force UTF-8 for Windows =====================
sys.stdout.reconfigure(encoding='utf-8')

# ===================== 1. Load Data =====================
DATA_FILE = "dataset.xlsx"  # or .csv

if not os.path.exists(DATA_FILE):
    raise FileNotFoundError(f"Put your {DATA_FILE} in the same folder!")

if DATA_FILE.endswith(".csv"):
    for encoding in ['utf-8', 'latin1', 'cp1252', 'iso-8859-1']:
        try:
            df = pd.read_csv(DATA_FILE, encoding=encoding, on_bad_lines='skip')
            print(f"Loaded CSV with encoding: {encoding}")
            break
        except:
            continue
    else:
        raise Exception("Cannot read CSV!")
elif DATA_FILE.endswith(".xlsx"):
    df = pd.read_excel(DATA_FILE)
    print("Loaded Excel file")
else:
    raise Exception("Use .csv or .xlsx")

df.columns = [col.strip().lower() for col in df.columns]
print(f"Loaded {len(df)} rows")

# ===================== 2. Clean & Map Emotions =====================
df = df[['text', 'emotion']].dropna().reset_index(drop=True)
df['text'] = df['text'].astype(str).str.strip()
df = df[df['text'].str.len() > 3]
df['emotion'] = df['emotion'].str.lower().str.strip()

# Normalize emotion labels
safe_map = {
    'happy': 'joy', 'happiness': 'joy',
    'depression': 'depressed', 'depressed': 'depressed',
    'anxiety': 'anxious',
    'scared': 'fear', 'afraid': 'fear',
    'shock': 'surprised', 'shocked': 'surprised', 'wow': 'surprised',
    'confusing': 'confused',
    'digust':'disgusting,disgusted,disgust',
}
df['emotion'] = df['emotion'].replace(safe_map)

allowed_emotions = {'joy', 'surprised', 'confused', 'anxious', 'depressed', 'fear', 'sad','disgust'}
df = df[df['emotion'].isin(allowed_emotions)].reset_index(drop=True)

# Map to sentiment
sentiment_map = {
    'joy': 'positive',
    'surprised': 'positive',
    'happy':'positive',
    'confused': 'neutral',
    'anxious': 'negative',
    'depressed': 'negative',
    'fear': 'negative',
    'sad': 'negative',
    'disgust': 'negative'
}
df['sentiment'] = df['emotion'].map(sentiment_map)

print("\nEmotion Distribution:")
print(df['emotion'].value_counts())
print("\nSentiment Distribution:")
print(df['sentiment'].value_counts())

# ===================== 3. ONE SHARED TF-IDF (THE FIX!) =====================
print("\nFitting shared TF-IDF vectorizer on ALL text...")
tfidf = TfidfVectorizer(
    ngram_range=(1, 3),
    max_features=30000,
    lowercase=True,
    sublinear_tf=True
)
X_all_vec = tfidf.fit_transform(df['text'])  # Fit on full data

# ===================== 4. Split AFTER vectorizing =====================
X_train, X_test, y_emo_train, y_emo_test, y_sent_train, y_sent_test = train_test_split(
    X_all_vec,
    df['emotion'],
    df['sentiment'],
    test_size=0.2,
    random_state=42,
    stratify=df['emotion']
)

# ===================== 5. Train Emotion Model + SMOTE =====================
print("\nBalancing emotion classes with SMOTE...")
smote_emo = SMOTE(random_state=42)
X_train_emo_bal, y_train_emo_bal = smote_emo.fit_resample(X_train, y_emo_train)

print("Training emotion classifier...")
emo_clf = LogisticRegression(max_iter=2000, solver='saga', n_jobs=-1)
emo_clf.fit(X_train_emo_bal, y_train_emo_bal)

print("\nEmotion Model Performance:")
y_emo_pred = emo_clf.predict(X_test)
print(classification_report(y_emo_test, y_emo_pred, zero_division=0))

# ===================== 6. Train Sentiment Model + SMOTE =====================
print("\nBalancing sentiment classes with SMOTE...")
smote_sent = SMOTE(random_state=42)
X_train_sent_bal, y_train_sent_bal = smote_sent.fit_resample(X_train, y_sent_train)

print("Training sentiment classifier...")
sent_clf = LogisticRegression(max_iter=2000, solver='saga', n_jobs=-1)
sent_clf.fit(X_train_sent_bal, y_train_sent_bal)

print("\nSentiment Model Performance:")
y_sent_pred = sent_clf.predict(X_test)
print(classification_report(y_sent_test, y_sent_pred, zero_division=0))

# ===================== 7. SAVE MODELS WITH SHARED TF-IDF =====================
with open('emotion_model.pkl', 'wb') as f:
    pickle.dump({
        "tfidf": tfidf,
        "model": emo_clf
    }, f)
print("\nEmotion model saved → emotion_model.pkl")

with open ('sentiment_model.pkl', 'wb') as f:
    pickle.dump({
        "tfidf": tfidf,   # SAME vectorizer!
        "model": sent_clf
    }, f)
print("Sentiment model saved → sentiment_model.pkl")

# ===================== 8. Test Function =====================
def predict(text: str):
    with open('emotion_model.pkl', 'rb') as f:
        emo = pickle.load(f)
    with open('sentiment_model.pkl', 'rb') as f:
        sent = pickle.load(f)

    vec = emo["tfidf"].transform([text])  # Same vectorizer

    emo_pred = emo["model"].predict(vec)[0].capitalize()
    emo_conf = round(np.max(emo["model"].predict_proba(vec)[0]), 3)
    sent_pred = sent["model"].predict(vec)[0].capitalize()
    sent_conf = round(np.max(sent["model"].predict_proba(vec)[0]), 3)

    return {
        "text": text,
        "emotion": emo_pred,
        "emotion_confidence": emo_conf,
        "sentiment": sent_pred,
        "sentiment_confidence": sent_conf
    }

# ===================== 9. Run Tests =====================
if __name__ == "__main__":
    print("\n" + "="*80)
    print("TESTING FIXED MODELS")
    print("="*80)

    tests = [
        "why is everyone leaving me alone",
        "i feel so depressed yaar kuch achha nahi lag raha",
        "mujhe bahut anxiety ho rahi hai",
        "AREY WAH! Ye to badiya surprise hai!",
        "aaj to full maza aa gaya has has ke pet dukh gaya",
        "mujhe dar lag raha hai"
    ]

    for t in tests:
        res = predict(t)
        print(f"{res['emotion']:10} ({res['emotion_confidence']}) | {res['sentiment']:8} ({res['sentiment_confidence']}) → {res['text']}")