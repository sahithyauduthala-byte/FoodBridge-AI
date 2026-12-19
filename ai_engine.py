from datetime import date

def recommend_donations(donations):
    """Transparent heuristic ranking; this is AI-assisted decision support, not a trained ML model."""
    today = date.today()
    ranked = []
    for donation in donations:
        try:
            days_left = (date.fromisoformat(donation["expiry_date"]) - today).days
        except (ValueError, TypeError):
            days_left = 7
        freshness_score = max(0, min(50, 50 - max(0, days_left) * 5))
        quantity = float(donation.get("quantity") or 0)
        quantity_score = min(25, quantity * 2.5)
        category_score = 15 if donation.get("category") in ("Cooked Meals", "Fruits", "Vegetables") else 10
        urgency_score = 10 if days_left <= 1 else 5 if days_left <= 3 else 0
        score = round(min(100, freshness_score + quantity_score + category_score + urgency_score))
        item = dict(donation)
        item["match_score"] = score
        ranked.append(item)
    return sorted(ranked, key=lambda x: (x["match_score"], x["expiry_date"]), reverse=True)

def food_safety_note():
    return [
        "Only list food that is safe, wholesome and legally eligible for donation.",
        "Record accurate preparation, storage and use-by information.",
        "Clearly disclose known allergens and cross-contact risks.",
        "Keep food at appropriate temperatures during storage and transport.",
        "Do not donate food past its use-by date or food with uncertain handling history.",
        "Arrange prompt pickup and verify condition at handover."
    ]
