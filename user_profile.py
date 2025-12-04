import streamlit as st
import json, os
from datetime import datetime

def get_profile_file(username=None):
    """Get profile file path for specific user or default."""
    if username:
        return os.path.join(os.path.dirname(__file__), f"user_profile_{username}.json")
    return os.path.join(os.path.dirname(__file__), "user_profile.json")

# For backward compatibility
PROFILE_FILE = get_profile_file()

# Styles
st.markdown("""
<style>
.card { border-radius:12px; padding:12px; margin-bottom:12px; box-shadow:0 6px 18px rgba(0,0,0,0.06); background:linear-gradient(90deg,#fff,#fbfdff); }
.small-muted { color:#666; font-size:0.9rem; }
.recommend { font-weight:700; padding:6px 10px; border-radius:999px; display:inline-block; }
.recom-yes { background:#e6ffed; color:#0b7b3f; }
.recom-neutral { background:#fff7e6; color:#a05b00; }
.recom-no { background:#ffe6e6; color:#a10b0b; }
.meta { color:#666; font-size:0.9rem; margin-bottom:8px; }
.rule-badge { background:#eef; padding:4px 8px; border-radius:8px; font-size:0.85rem; color:#064; margin-right:6px;}
</style>
""", unsafe_allow_html=True)

# ---------------------------
# Persistence helpers
# ---------------------------
def save_profile_to_disk(profile):
    """Save profile as JSON. Returns True on success, False on failure."""
    username = st.session_state.get('username')
    profile_file = get_profile_file(username) if username else PROFILE_FILE
    try:
        with open(profile_file, "w", encoding="utf-8") as f:
            json.dump({"profile": profile, "saved_at": datetime.utcnow().isoformat()}, f, indent=2)
        return True
    except Exception:
        return False

def load_profile_from_disk():
    """Load profile JSON from disk if present. Return profile dict or None."""
    username = st.session_state.get('username')
    profile_file = get_profile_file(username) if username else PROFILE_FILE
    if os.path.exists(profile_file):
        try:
            with open(profile_file, "r", encoding="utf-8") as f:
                d = json.load(f)
                return d.get("profile")
        except Exception:
            return None
    return None

# ---------------------------
# Defaults & ensure
# ---------------------------
def default_profile():
    return {
        "name": "",
        "age": None,
        "gender": "Prefer not to say",
        "allergies": [],
        "diet": "No restriction",
        "activity_level": "Moderate",
        "goal": "Maintain weight",
        "daily_calorie_goal": 2000,
        "medical_conditions": [],
        "medications": [],
        "portion_pref": "Normal"
    }

def ensure_profile():
    """Ensure a profile dictionary exists in st.session_state (load from disk if possible)."""
    if 'profile' not in st.session_state:
        disk = load_profile_from_disk()
        st.session_state['profile'] = disk if disk else default_profile()

# ---------------------------
# Small rule DB and benefits
# ---------------------------
RULE_DB = {
    "diabetes": {
        "high_sugar": ["banana","mango","grapes","date","pineapple","watermelon"],
        "advice": "High natural sugar — reduce portion or avoid if glucose is not controlled."
    },
    "hypertension": {
        "high_sodium": ["pickle","processed","canned","salty","ham","bacon"],
        "advice": "Likely high in sodium — limit to control blood pressure."
    },
    "kidney": {
        "high_potassium": ["banana","potato","avocado","spinach"],
        "advice": "High potassium — discuss with your clinician if you have reduced kidney function."
    }
}

BENEFITS_DB = {
    "banana": "Good source of potassium and quick energy. May help with muscle function and electrolytes.",
    "apple": "Contains fiber (pectin) and polyphenols — supports digestion and may help blood sugar regulation.",
    "pear": "High in fiber and water content — good for digestion and satiety.",
    "mango": "Rich in vitamin A and vitamin C; tasty but higher in natural sugars.",
    "strawberry": "High in vitamin C and antioxidants; low in calories.",
    "tomato": "Rich in lycopene and vitamin C; good for heart health.",
    "potato": "Starchy carbohydrate; provides energy and potassium — portion control advised if weight loss is a goal.",
    "avocado": "High in healthy monounsaturated fats and fiber; nutrient-dense but calorie-heavy."
}

SWAPS = {
    "banana": "apple or pear (lower glycemic effect)",
    "mango": "berries (lower sugar)",
    "potato": "smaller portion or sweet potato (if appropriate)"
}

def contains_any(name, keywords):
    name = name.lower()
    return any(k in name for k in keywords)

# ---------------------------
# ML-like quick scorer (optional)
# ---------------------------
def ml_score(item_name, calories, freshness_label, profile):
    score = 0.0
    item = item_name.lower()
    medical = [m.lower() for m in profile.get('medical_conditions', [])]
    allergies = [a.lower() for a in profile.get('allergies', [])]
    meds = [m.lower() for m in profile.get('medications', [])]

    for a in allergies:
        if a and a in item:
            return 0.99
    if freshness_label and freshness_label.lower() not in ("fresh","fresh 🍏"):
        return 0.95
    if "diabetes" in medical and contains_any(item, RULE_DB["diabetes"]["high_sugar"]):
        score += 0.6
    if "hypertension" in medical and contains_any(item, RULE_DB["hypertension"]["high_sodium"]):
        score += 0.4
    if any(k in medical for k in ("kidney disease","kidney")) and contains_any(item, RULE_DB["kidney"]["high_potassium"]):
        score += 0.4
    if calories and calories > 150:
        score += 0.15
    age = profile.get('age') or 0
    if age >= 75:
        score += 0.05
    if any("warfarin" in m for m in meds) and ("spinach" in item or "kale" in item):
        score += 0.3
    return min(1.0, score)

# ---------------------------
# Advice engine (deterministic unless use_ml=True)
# ---------------------------
def get_advice(item_name, calories_per_100g, confidence, freshness, profile, use_ml=False):
    item = item_name.lower()
    medical = [m.lower() for m in profile.get('medical_conditions', [])]
    allergies = [a.lower() for a in profile.get('allergies', [])]
    meds = [m.lower() for m in profile.get('medications', [])]

    if use_ml:
        score = ml_score(item_name, calories_per_100g, freshness, profile)
        if score >= 0.7:
            reason = f"ML risk score {score:.2f} indicates high risk based on your profile."
            details = BENEFITS_DB.get(item, "This item may be risky given your profile.")
            return ("Not recommended", reason, details, "no")
        elif score >= 0.35:
            reason = f"ML risk score {score:.2f} indicates moderate risk — limit portion."
            details = BENEFITS_DB.get(item, "Consider limiting portion size and pairing with protein/fiber.")
            return ("Limit / Neutral", reason, details, "neutral")
        else:
            reason = f"ML risk score {score:.2f} indicates low risk for you."
            details = BENEFITS_DB.get(item, "This food can be included in moderation.")
            return ("Recommended", reason, details, "yes")

    # Deterministic rules
    for a in allergies:
        if a and a in item:
            reason = f"Contains '{a}' — allergy risk"
            details = f"This food contains an ingredient you listed as an allergy ('{a}'). Avoid to prevent allergic reaction."
            tip = "Tip: Always avoid known allergens; check packaging for cross-contamination."
            return ("Not recommended", reason + " " + tip, details, "no")

    if freshness and freshness.lower() not in ("fresh","fresh 🍏"):
        reason = f"Detected as '{freshness}' — avoid consumption"
        details = "The freshness model flagged this image as not fresh. Consuming spoiled food may cause foodborne illness."
        tip = "Tip: Discard and do not consume; wash hands after handling."
        return ("Not recommended", reason + " " + tip, details, "no")

    if "diabetes" in medical:
        if contains_any(item, RULE_DB["diabetes"]["high_sugar"]):
            reason = RULE_DB["diabetes"]["advice"]
            details = BENEFITS_DB.get(item, "Higher-sugar fruit — watch portion and carbs; pair with protein/fiber.")
            tip = "Tip: Choose lower-sugar fruits (berries) or limit portion to 1 small serving."
            return ("Not recommended", reason + " " + tip, details, "no")

    if "hypertension" in medical:
        if contains_any(item, RULE_DB["hypertension"]["high_sodium"]):
            reason = RULE_DB["hypertension"]["advice"]
            details = BENEFITS_DB.get(item, "Likely high-sodium item — reduce intake.")
            tip = "Tip: Choose fresh unprocessed alternatives and check sodium on labels."
            return ("Limit / Neutral", reason + " " + tip, details, "neutral")

    if any(k in medical for k in ("kidney disease","kidney")):
        if contains_any(item, RULE_DB["kidney"]["high_potassium"]):
            reason = RULE_DB["kidney"]["advice"]
            details = BENEFITS_DB.get(item, "High potassium — consult clinician.")
            tip = "Tip: Speak with your clinician about potassium limits tailored to you."
            return ("Limit / Neutral", reason + " " + tip, details, "neutral")

    if any("warfarin" in m for m in meds):
        if "spinach" in item or "kale" in item:
            reason = "May interact with warfarin — monitor INR and consult clinician"
            details = "Leafy greens contain vitamin K which can affect warfarin. Keep vitamin K intake consistent and check with your doctor."
            tip = "Tip: Keep vitamin K intake consistent week-to-week; consult your doctor before diet changes."
            return ("Limit / Neutral", reason + " " + tip, details, "neutral")

    if profile.get("goal") == "Lose weight" and calories_per_100g and calories_per_100g > 120:
        reason = f"High calorie ({calories_per_100g} cal/100g) — consider smaller portion"
        details = BENEFITS_DB.get(item, "Calorie-dense item; reduce portion or pair with low-cal veggies.")
        tip = "Tip: Measure portions and pair with vegetables to increase satiety without extra calories."
        return ("Limit / Neutral", reason + " " + tip, details, "neutral")

    reason = "Fits your profile and freshness looks OK."
    details = BENEFITS_DB.get(item, "This food provides nutrients; include it as part of a balanced diet.")
    tip = "Tip: Include varied foods and balance macronutrients across meals."
    return ("Recommended", reason + " " + tip, details, "yes")

# ---------------------------
# UI: profile page
# ---------------------------
def profile_page():
    ensure_profile()
    profile = st.session_state['profile']

    st.title("👤 My Profile — Personalized Nutrition")
    st.write("Fill in your details. We use this info to personalize food advice when you upload images.")

    # form to edit profile
    with st.form("profile_form"):
        left, right = st.columns(2)
        with left:
            profile['name'] = st.text_input("Full name", value=profile.get('name',''))
            profile['age'] = st.number_input("Age", min_value=1, max_value=120, value=profile.get('age') or 25)
            profile['gender'] = st.selectbox("Gender", ["Prefer not to say","Female","Male","Other"], index=0)
            profile['activity_level'] = st.selectbox("Activity level", ["Low","Moderate","High"], index=1)
            profile['goal'] = st.selectbox("Health goal", ["Lose weight","Maintain weight","Gain weight"], index=1)
            profile['daily_calorie_goal'] = st.number_input("Daily calorie goal (kcal)", min_value=800, max_value=6000, value=profile.get('daily_calorie_goal') or 2000)
        with right:
            profile['diet'] = st.selectbox("Dietary preference", ["No restriction","Vegetarian","Vegan","Pescatarian","Keto","Halal"], index=0)
            allergy_options = ["Peanuts","Tree nuts","Milk","Eggs","Wheat","Soy","Fish","Shellfish","Gluten","Other","None"]
            default_all = [a.title() for a in profile.get('allergies') if a]
            chosen = st.multiselect("Allergies (choose all that apply)", allergy_options, default=default_all)
            if "None" in chosen and len(chosen) > 1:
                chosen = [c for c in chosen if c != "None"]
            profile['allergies'] = [c.lower() for c in chosen if c and c != "None"]
            meds = st.text_input("Regular medications (comma separated)", value=",".join(profile.get('medications') or []))
            profile['medications'] = [m.strip() for m in meds.split(",") if m.strip()]
            profile['medical_conditions'] = st.multiselect("Medical conditions", ["Diabetes","Hypertension","Kidney disease","Heart condition","None"], default=profile.get('medical_conditions') or [])

        submitted = st.form_submit_button("Save profile")
        if submitted:
            if "None" in profile['medical_conditions'] and len(profile['medical_conditions'])>1:
                profile['medical_conditions'] = [x for x in profile['medical_conditions'] if x!="None"]
            st.session_state['profile'] = profile

            # attempt to save to disk and show popup feedback
            ok = save_profile_to_disk(profile)
            if ok:
                st.success(f"Profile saved — Welcome, {profile.get('name') or 'User'}!")
                st.balloons()
                st.session_state['profile_saved_at'] = datetime.utcnow().isoformat()
                # also set a small flag in session state
                st.session_state['profile_just_saved'] = True
                st.session_state['profile_welcome_name'] = profile.get('name') or 'User'
            else:
                st.error("Could not save profile to disk, but it is stored for this session.")
                st.session_state['profile_just_saved'] = True
                st.session_state['profile_welcome_name'] = profile.get('name') or 'User'

    st.markdown("---")

    # ML toggle
    use_ml = st.checkbox("Enable ML-assisted recommendations (optional)", value=False)
    if use_ml:
        st.info("ML-assisted recommendations are an assistive scoring function based on your profile (fast, local).")    # profile summary
    st.subheader("Profile summary")
    pcols = st.columns([1,2])
    with pcols[0]:
        st.write("**Name**")
        st.write("**Age**")
        st.write("**Gender**")
        st.write("**Diet**")
        st.write("**Medical**")
    with pcols[1]:
        st.write(profile.get('name') or "-")
        st.write(profile.get('age') or "-")
        st.write(profile.get('gender') or "-")
        st.write(profile.get('diet') or "-")
        st.write(", ".join(profile.get('medical_conditions') or []) or "-")

    st.markdown("---")
    st.subheader("Personalized Advice")
    detected = st.session_state.get('last_detections_preview', [])
    freshness_map = st.session_state.get('last_freshness_preview', {})

    if not detected:
        st.info("No detections yet — upload an image in Image Upload to get personalized advice.")
        return

    # Fetch Fitbit data
    try:
        from fitbit import get_fitbit_data_with_fallback
        fit_data = get_fitbit_data_with_fallback()
    except:
        fit_data = {
            "steps": 6000,
            "calories": 2000,
            "heart_rate": 76,
            "water_ml": 1800,
            "sugar_g": 20
        }

    # Calculate total detected calories
    total_detected_cal = sum(cal for _, cal, _ in detected)
    
    # Activity-based context
    activity_context = []
    steps = fit_data.get("steps", 0)
    burned_cal = fit_data.get("calories", 0)
    
    if steps < 4000:
        activity_context.append("🚶 Low activity today — lighter meals recommended")
    elif steps > 9000:
        activity_context.append("🏃 High activity — you need more energy!")
    
    if fit_data.get("water_ml", 0) < 1500:
        activity_context.append("💧 Hydration low — drink more water")
    
    if fit_data.get("sugar_g", 0) > 40:
        activity_context.append("🍬 Sugar intake high today — avoid more sweets")

    # Show activity summary
    if activity_context:
        st.info("📊 **Today's Activity Context:** " + " • ".join(activity_context))

    # show personalized cards with enhanced details
    cols = st.columns(2)
    for i, (item, cal, conf) in enumerate(detected):
        freshness = freshness_map.get(item, "Unknown")
        label, reason, details, tag = get_advice(item, cal, conf, freshness, profile, use_ml=use_ml)
        cls = "recom-yes" if tag=="yes" else ("recom-no" if tag=="no" else "recom-neutral")
        
        # Enhanced details
        item_lower = item.lower()
        
        # 1. Portion size recommendation based on goal
        goal = profile.get('goal', 'Maintain weight')
        daily_goal = profile.get('daily_calorie_goal', 2000)
        
        if goal == "Lose weight":
            portion_g = max(50, min(100, int(150 * 1800 / daily_goal)))  # Smaller portions
        elif goal == "Gain weight":
            portion_g = max(100, min(200, int(150 * 2500 / daily_goal)))  # Larger portions
        else:
            portion_g = 100  # Standard portion
        
        portion_cal = int(cal * portion_g / 100)
        percent_of_daily = (portion_cal / daily_goal) * 100
        
        # 2. Activity level consideration
        activity_advice = ""
        activity_level = profile.get('activity_level', 'Moderate')
        if activity_level == "High" and cal < 100:
            activity_advice = "⚡ Your high activity level allows for energy-dense foods. "
        elif activity_level == "Low" and cal > 150:
            activity_advice = "⚠️ With low activity, watch portion sizes on calorie-dense foods. "
        
        # 3. Dietary preference matching
        diet_match = ""
        diet_pref = profile.get('diet', 'No restriction')
        if diet_pref == "Vegan":
            if item_lower in ["banana", "apple", "broccoli", "kiwi", "mango", "strawberry", "tomato", "avocado"]:
                diet_match = "✅ Vegan-friendly. "
        elif diet_pref == "Keto":
            if cal > 100 and item_lower in ["avocado"]:
                diet_match = "✅ Keto-friendly (high fat, low carb). "
            elif item_lower in ["banana", "mango", "potato"]:
                diet_match = "⚠️ High carb — not ideal for keto. "
        
        # 4. Fitbit-based advice
        fitbit_advice = ""
        if steps > 10000 and item_lower == "banana":
            fitbit_advice = "🏃 Great post-exercise snack for your active day! "
        elif burned_cal > 2500 and cal < 100:
            fitbit_advice = "🔥 You burned a lot today — this light option fits well. "
        
        # Custom rules for specific items
        if item_lower == "broccoli":
            details = "Rich in fiber, vitamins C & K, and antioxidants — great for overall health."
        elif item_lower == "banana":
            details += " Provides potassium and quick energy."
            if "diabetes" in [x.lower() for x in profile.get("medical_conditions", [])]:
                details += " Limit portion due to sugar content."
        elif item_lower == "kiwi":
            details += " High vitamin C & fiber; supports immunity and digestion."
        
        # Combine all enhanced details
        enhanced_details = f"{diet_match}{activity_advice}{fitbit_advice}{details}"
        
        with cols[i % 2]:
            st.markdown(f"<div class='card'><h4>{item} <span class='small-muted'>— {conf:.0%} confidence</span></h4>", unsafe_allow_html=True)
            st.markdown(f"<p class='meta'>{cal} cal/100g · Freshness: {freshness}</p>", unsafe_allow_html=True)
              # Portion recommendation
            st.markdown(f"<p class='small-muted'>📏 <strong>Suggested portion:</strong> {portion_g}g = {portion_cal} cal ({percent_of_daily:.1f}% of daily goal)</p>", unsafe_allow_html=True)
            st.markdown(f"<p><span class='recommend {cls}'>{label}</span> <span class='small-muted'> — {reason}</span></p>", unsafe_allow_html=True)
            st.markdown(f"<p class='small-muted'><strong>Why:</strong> {enhanced_details}</p>", unsafe_allow_html=True)
            
            swap = SWAPS.get(item_lower)
            if swap and tag != "yes":
                st.markdown(f"**Suggestion:** Try *{swap}* instead.", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)


# ensure profile is loaded on import (so Sapp image analysis uses saved profile immediately)
ensure_profile()