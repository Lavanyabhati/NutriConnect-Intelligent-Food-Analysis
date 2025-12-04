# nutrition_predict.py
def predict_nutrition_recommendation(detected_items, freshness_label, fit_data, profile):
    """
    Returns a list of personalized advice strings based on food detected, freshness,
    activity & health metrics, and user profile.
    """
    advice = []

    # Activity based
    steps = fit_data.get("steps", 0)
    calories = fit_data.get("calories", 0)
    water = fit_data.get("water_ml", 0)
    sugar = fit_data.get("sugar_g", 0)

    if steps < 4000:
        advice.append("Low activity — consider light meals and more movement.")
    elif steps > 9000:
        advice.append("High activity — include protein and complex carbs.")

    if calories < profile.get("daily_calorie_goal", 2000) - 500:
        advice.append("Calorie intake low — add nutrient-dense foods.")
    if water < 1500:
        advice.append("Hydration low — drink more water or eat hydrating fruits.")
    if sugar > 40:
        advice.append("High sugar intake — reduce sweets today.")

    # Food & freshness based
    for item_name, cals, conf in detected_items:
        if freshness_label and "fresh" in freshness_label.lower():
            advice.append(f"{item_name}: Fresh — safe to eat, suggested portion 100–150g.")
        elif freshness_label and "stale" in freshness_label.lower():
            advice.append(f"{item_name}: Stale — avoid consuming.")
        else:
            advice.append(f"{item_name}: Freshness unclear — check manually.")

        # Medical tailoring
        if "diabetes" in [x.lower() for x in profile.get("medical_conditions", [])]:
            if item_name.lower() in ["banana", "mango", "juice", "grapes"]:
                advice.append(f"{item_name}: Limit portion due to diabetes.")

    return advice
