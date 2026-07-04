def calculate_risk(entities):
    entities = entities or []

    scores = {
        "EMAIL": 20,
        "PHONE": 25,
        "AADHAR": 40,
        "PAN": 35,
    }

    total = 0

    for e in entities:
        total += scores.get(e["type"], 10)

    return min(total, 100)