"""Explainable weighted-rule guidance. Not an admission or transfer decision."""
def recommend(kb, answers):
    """answers: {question id: 1..5}. 3 is neutral."""
    ids = {q["id"] for q in kb.questions}
    if set(answers) != ids or any(v not in (1, 2, 3, 4, 5) for v in answers.values()):
        raise ValueError("Please answer every question with a value from 1 to 5.")
    results = []
    for pid, prog in kb.programs.items():
        best = sum(q["weights"].get(pid, 0) for q in kb.questions) * 2
        points, factors, against = 0, [], []
        for q in kb.questions:
            w, a = q["weights"].get(pid, 0), answers[q["id"]]
            gain = w * (a - 3)
            points += gain
            if w and a >= 4:
                factors.append((gain, f"You agreed with '{q['text']}' (weight {w} for {pid})"))
            if w and a <= 2:
                against.append((gain, f"You disagreed with '{q['text']}' (weight {w} for {pid})"))
        score = round(50 + 50 * points / best, 1) if best else 50.0
        results.append({"program": pid, "name": prog["name"], "description": prog["description"], "score": score,
                        "supporting": [t for _, t in sorted(factors, reverse=True)],
                        "opposing": [t for _, t in sorted(against)]})
    results.sort(key=lambda r: (-r["score"], r["program"]))
    clear = results[0]["score"] - results[1]["score"] >= 5
    return {"ranking": results, "clear": clear}
