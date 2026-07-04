EMOTIONS = {
    "anger": [
        "hate", "angry", "furious", "annoyed",
        "stupid", "idiot", "damn", "frustrated"
    ],

    "fear": [
        "afraid", "scared", "panic",
        "worried", "threat", "danger"
    ],

    "sadness": [
        "sad", "depressed", "cry",
        "upset", "hurt"
    ],

    "joy": [
        "happy", "great", "excellent",
        "love", "awesome"
    ]
}

def detect_emotion(text):
    text = text.lower()

    for emotion, words in EMOTIONS.items():
        for word in words:
            if word in text:
                return emotion

    return "neutral"