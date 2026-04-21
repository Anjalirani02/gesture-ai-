# Simple AI Text 

words = [
    "hello", "hi", "how", "are", "you",
    "i", "am", "fine", "thank", "thanks",
    "good", "morning", "night", "yes", "no",
    "python", "project", "gesture", "ai", "code"
]

def predict_text(text):
    last_word = text.split(" ")[-1]

    suggestions = []

    for word in words:
        if word.startswith(last_word.lower()):
            suggestions.append(word)

    return suggestions[:3]