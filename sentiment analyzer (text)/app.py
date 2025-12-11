from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import numpy as np
import os
import re  # new

# ===================== Load Models =====================
if not os.path.exists('emotion_model.pkl') or not os.path.exists('sentiment_model.pkl'):
    raise FileNotFoundError("Models not found! Run backend.py first to train and save models.")

with open('emotion_model.pkl', 'rb') as f:
    emotion_model = pickle.load(f)

with open('sentiment_model.pkl', 'rb') as f:
    sentiment_model = pickle.load(f)

app = Flask(__name__)
CORS(app)

# ===================== Text Preprocessing Function =====================
def preprocess_text(text: str) -> str:
    """
    Apply same preprocessing as training:
    - Strip whitespace
    - Lowercase
    - Remove special characters (optional)
    """
    text = text.strip().lower()
    # Remove weird invisible characters and non-alphanumerics except spaces
    text = re.sub(r'[^a-z0-9\s]', '', text)
    return text

@app.route("/predict", methods=["POST"])
def predict_route():
    data = request.get_json()

    if not data or "text" not in data or not data["text"].strip():
        return jsonify({"error": "Missing or empty 'text' field"}), 400

    text = preprocess_text(data["text"])
    
    print("Received text:", repr(text))
    vec = emotion_model["tfidf"].transform([text])
    emo_pred = emotion_model["model"].predict(vec)[0].capitalize()
    sent_pred = sentiment_model["model"].predict(vec)[0].capitalize()
    print("Predicted emotion:", emo_pred)
    print("Predicted sentiment:", sent_pred)


    emo_conf = round(np.max(emotion_model["model"].predict_proba(vec)[0]), 3)
    sent_conf = round(np.max(sentiment_model["model"].predict_proba(vec)[0]), 3)

    # Debug prints (optional, can remove later)
    print(f"Text: {text}")
    print(f"Emotion: {emo_pred}, Sentiment: {sent_pred}")
    

    return jsonify({
        "text": data["text"],  # return original text
        "emotion": emo_pred,
        "sentiment": sent_pred,
        "emotion_confidence": emo_conf,
        "sentiment_confidence": sent_conf
    })

if __name__ == "__main__":
    print("VibeCheck Infinity Server Running -> http://127.0.0.1:5000")
    print("Press CTRL+C to stop")
    app.run(debug=True)
