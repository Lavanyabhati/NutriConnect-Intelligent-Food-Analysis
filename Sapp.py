
import streamlit as st
from PIL import Image
import pandas as pd
import yaml
from yaml.loader import SafeLoader
import streamlit_authenticator as stauth
from cal import load_model, predict_image, calculate_calories
from nutrition_predict import predict_nutrition_recommendation
from fitbit_utils import get_dummy_fitbit_data
import user_profile
from fitbit import get_fitbit_data_with_fallback


# ---------------------------
# App Config (must be first Streamlit command)
# ---------------------------
st.set_page_config(page_title="NutriConnect", page_icon="🍎", layout="wide")

# Load authentication config
with open('config.yaml') as file:
    config = yaml.load(file, Loader=SafeLoader)

# Create authenticator object
authenticator = stauth.Authenticate(
    config['credentials'],
    config['cookie']['name'],
    config['cookie']['key'],
    config['cookie']['expiry_days']
)

# ---------------------------
# Session State Defaults
# ---------------------------
st.session_state.setdefault('last_detections_preview', [])
st.session_state.setdefault('last_freshness_preview', {})
st.session_state.setdefault('profile', {
    "name": "",
    "age": None,
    "gender": "Prefer not to say",
    "allergies": [],
    "diet": "No restriction",
    "activity_level": "Moderate",
    "goal": "Maintain weight",
    "daily_calorie_goal": 2000,
    "medical_conditions": [],
    "medications": []
})

# Styling
st.markdown("""
    <style>
        .stApp { background-color: #f3fbff; color:#0b2a2b; }
        [data-testid="stSidebar"] { background-color: #f7fdff; }
        .hero { padding:10px 18px 22px 18px; border-radius:12px; }
        .hero-inner { background: linear-gradient(90deg,#e8f7ff,#ffffff); padding:28px; border-radius:12px; box-shadow: 0 8px 24px rgba(2,24,49,0.04); display:flex; gap:20px; align-items:center; }
        .hero-text { max-width:760px; }
        .feature { padding:18px; border-radius:10px; background:#fff; box-shadow:0 6px 18px rgba(2,24,49,0.03); }
        .small-muted { color:#556; font-size:0.9rem; }
        .team { color:#234; font-weight:600; }
        .footer { text-align:center; color:#345; margin-top:18px; padding:10px 0; }
        h1,h2,h3 { color:#06384a; margin:0; }
        .hero-image { border-radius:12px; max-height:360px; object-fit:cover; width:100%; }
    </style>
""", unsafe_allow_html=True)

# ---------------------------
# Login/Authentication Page
# ---------------------------
try:
    authenticator.login()
except Exception as e:
    st.error(f"Login error: {e}")

# Access authentication status from session state
name = st.session_state.get("name")
authentication_status = st.session_state.get("authentication_status")
username = st.session_state.get("username")

if authentication_status == False:
    st.error('❌ Username/password is incorrect')
    # st.markdown("---")
    # st.markdown("<p style='text-align: center; color: #666; font-size: 0.9rem;'>Demo Credentials:</p>", unsafe_allow_html=True)
    # st.markdown("<p style='text-align: center; color: #666; font-size: 0.85rem;'>Username: <code>admin</code> | Password: <code>admin123</code></p>", unsafe_allow_html=True)
    # st.markdown("<p style='text-align: center; color: #666; font-size: 0.85rem;'>Username: <code>user1</code> | Password: <code>password1</code></p>", unsafe_allow_html=True)
    st.stop()

if authentication_status == None:
    st.warning('ℹ️ Please enter your username and password')
    # st.markdown("---")
    # st.markdown("<p style='text-align: center; color: #666; font-size: 0.9rem;'>Demo Credentials:</p>", unsafe_allow_html=True)
    # st.markdown("<p style='text-align: center; color: #666; font-size: 0.85rem;'>Username: <code>admin</code> | Password: <code>admin123</code></p>", unsafe_allow_html=True)
    # st.markdown("<p style='text-align: center; color: #666; font-size: 0.85rem;'>Username: <code>user1</code> | Password: <code>password1</code></p>", unsafe_allow_html=True)
    st.stop()

# User is authenticated - username is already in session state from authenticator

# ---------------------------
# Main App (only accessible after login)
# ---------------------------

# Try to load detection model once (if available)
try:
    model = load_model()
except Exception as e:
    st.warning(f"Detection model unavailable: {e}")
    model = None

# ---------------------------
# Sidebar Navigation
# ---------------------------
st.sidebar.title("🍎 NutriConnect")
st.sidebar.markdown(f"**👤 Logged in as:** {name}")
st.sidebar.markdown(f"**Username:** {username}")
st.sidebar.markdown("---")

# Logout button
authenticator.logout('Logout', 'sidebar')

st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigate",
    ["🏠 Home", "👤 Profile", "📸 Image Upload", "📚 Nutrition References", "⌚ Fitbit Report"]
)

# ---------------------------
# Home Page (updated look)
# ---------------------------
if page == "🏠 Home":
    # Big hero - image left, text right (image larger than before)
    st.markdown('<div class="hero">', unsafe_allow_html=True)
    st.markdown('<div class="hero-inner">', unsafe_allow_html=True)

    # Use columns so image is prominent (approx 55% image, 45% text)
    col_img, col_txt = st.columns([1.3, 1])
    with col_img:
        # Larger image
        st.image(
            "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=1600&q=80&auto=format&fit=crop",
            caption=None,
            use_container_width=True
        )
    with col_txt:
        st.markdown('<div class="hero-text">', unsafe_allow_html=True)
        st.markdown("<h1>NutriConnect</h1>", unsafe_allow_html=True)
        st.markdown("<h3>Your pocket assistant for food freshness, calories and personalised nutrition</h3>", unsafe_allow_html=True)
        st.write(
            "NutriConnect detects foods from images, estimates calories, predicts freshness, and gives "
            "personalised advice based on your profile (allergies, medical conditions, medications, goals)."
        )
        st.markdown("<div class='small-muted'>Quick flow: Save your profile → Upload a food image → Get freshness + personalized advice.</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Core features (kept as you liked them)
    st.markdown("### Core features")
    f1, f2, f3 = st.columns(3, gap="large")
    with f1:
        st.markdown("<div class='feature'><h4>📸 Detection</h4><p class='small-muted'>Detects common foods in an image and estimates calories per 100g.</p></div>", unsafe_allow_html=True)
    with f2:
        st.markdown("<div class='feature'><h4>🥗 Freshness</h4><p class='small-muted'>Uses a lightweight freshness model to classify whether food looks fresh or not.</p></div>", unsafe_allow_html=True)
    with f3:
        st.markdown("<div class='feature'><h4>👤 Personalized Advice</h4><p class='small-muted'>Your profile guides recommendations — allergies, diabetes, BP, medications are considered.</p></div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("<div class='team'>Made by Navya Thakur and Lavanya Bhati</div>", unsafe_allow_html=True)
    st.markdown("<div class='footer'>NutriConnect © 2025</div>", unsafe_allow_html=True)

# ---------------------------
# Profile Page (2nd)
# ---------------------------
elif page == "👤 Profile":
    user_profile.profile_page()

    # # ---------------------------
    # # Personalized Predictions & Recommendations
    # # ---------------------------
    # st.markdown("<hr>", unsafe_allow_html=True)
    # st.subheader("🧠 Personalized Predictions & Recommendations")
    #
    # profile = st.session_state.get("profile", {})
    # detected_items = st.session_state.get("last_detections_preview", [])
    # freshness_mapping = st.session_state.get("last_freshness_preview", {})
    #
    # # Fallback Fitbit data
    # try:
    #     fit_data = get_fitbit_data_with_fallback()
    # except:
    #     fit_data = {
    #         "steps": 6000,
    #         "calories": 2000,
    #         "heart_rate": 76,
    #         "water_ml": 1800,
    #         "sugar_g": 60
    #     }
    #
    # def build_recommendation(detected_items, freshness_mapping, fit_data, profile):
    #     advice = []
    #
    #     # Activity-based rules
    #     steps = fit_data.get("steps", 0)
    #     calories = fit_data.get("calories", 0)
    #     hr = fit_data.get("heart_rate", 0)
    #     water_ml = fit_data.get("water_ml", 0)
    #     sugar_g = fit_data.get("sugar_g", 0)
    #
    #     if steps < 4000:
    #         advice.append("Low activity — choose lighter, nutrient-dense foods.")
    #     elif steps > 9000:
    #         advice.append("High activity — include complex carbs and protein.")
    #
    #     if calories < profile.get("daily_calorie_goal", 2000) - 500:
    #         advice.append("You are low on calories today — consider adding energy-dense foods.")
    #
    #     if hr > 95:
    #         advice.append("Your heart rate is elevated — prefer cooling foods and reduce caffeine.")
    #
    #     if water_ml < 1500:
    #         advice.append("Hydration low — drink more water and hydrating fruits.")
    #
    #     if sugar_g > 40:
    #         advice.append("Sugar intake is high — avoid sweets today.")
    #
    #     # Food-specific rules
    #     for item_name, cals, conf in detected_items:
    #         freshness_label = freshness_mapping.get(item_name, "Unknown")
    #         name_lower = item_name.lower()
    #
    #         # Special handling for broccoli, banana, kiwi
    #         if name_lower in ["broccoli", "banana", "kiwi"]:
    #             if freshness_label and "fresh" in freshness_label.lower():
    #                 if name_lower == "broccoli":
    #                     advice.append("Broccoli is fresh — rich in fiber and vitamins, include it in your meal.")
    #                 elif name_lower == "banana":
    #                     advice.append("Banana is fresh — provides quick energy, watch portions if diabetic.")
    #                 elif name_lower == "kiwi":
    #                     advice.append("Kiwi is fresh — high in vitamin C and fiber, great for immunity.")
    #             elif freshness_label and "stale" in freshness_label.lower():
    #                 advice.append(f"{item_name}: Stale — avoid consuming.")
    #             else:
    #                 advice.append(f"{item_name}: Freshness unclear — check before eating.")
    #
    #             # Diabetes-specific guidance
    #             if "diabetes" in [x.lower() for x in profile.get("medical_conditions", [])]:
    #                 if name_lower == "banana":
    #                     advice.append("Banana: Limit portion due to diabetes.")
    #                 if name_lower == "kiwi":
    #                     advice.append("Kiwi: Suitable for diabetics in moderation.")
    #             continue  # skip to next item
    #
    #         # General items
    #         if freshness_label and "fresh" in freshness_label.lower():
    #             advice.append(f"{item_name}: Fresh — safe to eat. Suggested portion: 100–150g.")
    #         elif freshness_label and "stale" in freshness_label.lower():
    #             advice.append(f"{item_name}: Stale — avoid consuming.")
    #         else:
    #             advice.append(f"{item_name}: Freshness unclear — double-check manually.")
    #
    #         # Medical tailoring for other items
    #         if "diabetes" in [x.lower() for x in profile.get("medical_conditions", [])]:
    #             if name_lower in ["mango", "juice", "grapes"]:
    #                 advice.append(f"{item_name}: Limit portions due to diabetes.")
    #
    #     return advice
    #
    # final_advice = build_recommendation(detected_items, freshness_mapping, fit_data, profile)
    #
    # if final_advice:
    #     for a in final_advice:
    #         st.write("•", a)
    # else:
    #     st.info("No detections yet. Upload a food image to get personalized recommendations.")


# ---------------------------
# Image Upload / Camera Page
# ---------------------------
elif page == "📸 Image Upload":
    st.header("🍽 Food Image Analysis")
    option = st.radio("Choose input method:", ("Upload an image", "Use camera"))
    image = None
    image_path = None

    # Image selection
    if option == "Upload an image":
        uploaded_file = st.file_uploader("Choose an image...", type=["jpg","jpeg","png","webp"])
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            if image.mode == 'RGBA':
                image = image.convert('RGB')
            image_path = "uploaded_image.jpg"
            image.save(image_path)
    else:
        camera_image = st.camera_input("Take a picture")
        if camera_image is not None:
            image = Image.open(camera_image)
            if image.mode == 'RGBA':
                image = image.convert('RGB')
            image_path = "camera_image.jpg"
            image.save(image_path)

    # If image selected
    if image_path:
        # Show original + detect
        col1, col2 = st.columns(2)
        with col1:
            st.image(image, caption='Captured Image.', use_container_width=True)
            st.write("Classifying...")

        # Detection Model
        try:
            image_with_boxes, detection_details = predict_image(image_path, model)
        except Exception as e:
            st.error(f"Detection error: {e}")
            detection_details = []
            image_with_boxes = image

        with col2:
            st.image(image_with_boxes, caption='Processed Image.', use_container_width=True)

        # Calorie estimation
        try:
            detected_items = calculate_calories(detection_details)
        except Exception as e:
            st.error(f"Calorie calculation error: {e}")
            detected_items = []

        st.markdown("<h3>Detection Results:</h3>", unsafe_allow_html=True)
        if not detected_items:
            st.info("No objects detected.")
        else:
            for item, calories, confidence in detected_items:
                st.markdown(
                    f"<p style='font-size:18px;'>"
                    f"✅ {item} — {calories} cal/100g — Confidence: {confidence:.0%}"
                    f"</p>",
                    unsafe_allow_html=True
                )

        # ---------------------------
        # Freshness Detection
        # ---------------------------
        st.markdown("<hr>", unsafe_allow_html=True)
        st.subheader("🥗 Freshness Detection")

        try:
            from freshness_predict import predict_freshness
            freshness_res = predict_freshness(image_path)

            if isinstance(freshness_res, (list, tuple)) and len(freshness_res) >= 1:
                freshness_label = str(freshness_res[0])
                freshness_conf = freshness_res[1] if len(freshness_res) > 1 else None
            else:
                freshness_label = str(freshness_res)
                freshness_conf = None

            st.write(f"*Prediction:* {freshness_label}")

            if freshness_conf:
                try:
                    st.write(f"*Confidence:* {float(freshness_conf):.2f}")
                except:
                    pass

            # Reaction
            if freshness_label and "fresh" in freshness_label.lower():
                st.success("✅ The food looks fresh! Safe to consume.")
                st.balloons()
            else:
                st.warning("⚠ The food appears stale. Avoid consumption.")

        except Exception as e:
            st.error(f"Freshness model error: {e}")
            freshness_label = None

        # Save for profile
        freshness_mapping = {}
        try:
            if freshness_label:
                for item_name, _, _ in detected_items:
                    freshness_mapping[item_name] = freshness_label
            else:
                for item_name, _, _ in detected_items:
                    freshness_mapping[item_name] = "Unknown"
            st.session_state['last_freshness_preview'] = freshness_mapping
        except:
            st.session_state['last_freshness_preview'] = {}

        st.session_state['last_detections_preview'] = detected_items

        # # ---------------------------
        # # Fitbit Data (GitHub or dummy)
        # # ---------------------------
        # st.markdown("<hr>", unsafe_allow_html=True)
        # st.subheader("⌚ Activity & Health Data (Fitbit)")
        #
        # try:
        #     from fitbit import get_fitbit_data_with_fallback
        #     fit_data = get_fitbit_data_with_fallback()
        #
        #     st.metric("Steps", fit_data["steps"])
        #     st.metric("Calories Burned", fit_data["calories"])
        #     st.metric("Heart Rate (bpm)", fit_data["heart_rate"])
        #     st.metric("Water Intake (ml)", fit_data["water_ml"])
        #     st.metric("Sugar Intake (g)", fit_data["sugar_g"])
        #
        # except Exception as e:
        #     st.error(f"Error fetching Fitbit data: {e}")
        #     fit_data = {
        #         "steps": 6000,
        #         "calories": 2000,
        #         "heart_rate": 76,
        #         "water_ml": 1800,
        #         "sugar_g": 22
        #     }
        #
        # # ---------------------------
        # # Personalised Recommendation
        # # ---------------------------
        # st.markdown("<hr>", unsafe_allow_html=True)
        # st.subheader("🧠 Personalised Recommendation")
        #
        # profile = st.session_state.get("profile", {})
        #
        # def build_recommendation(detected_items, freshness_label, fit_data, profile):
        #     advice = []
        #
        #     # Activity-based rules
        #     steps = fit_data.get("steps", 0)
        #     calories = fit_data.get("calories", 0)
        #     hr = fit_data.get("heart_rate", 0)
        #     water_ml = fit_data.get("water_ml", 0)
        #     sugar_g = fit_data.get("sugar_g", 0)
        #
        #     if steps < 4000:
        #         advice.append("Low activity — choose lighter, nutrient-dense foods.")
        #     elif steps > 9000:
        #         advice.append("High activity — include complex carbs and protein.")
        #
        #     if calories < profile.get("daily_calorie_goal", 2000) - 500:
        #         advice.append("You are low on calories today — consider adding energy-dense foods.")
        #
        #     if hr > 95:
        #         advice.append("Your heart rate is elevated — prefer cooling foods and reduce caffeine.")
        #
        #     if water_ml < 1500:
        #         advice.append("Hydration low — drink more water and hydrating fruits.")
        #
        #     if sugar_g > 40:
        #         advice.append("Sugar intake is high — avoid sweets today.")
        #
        #     # Food-specific rules
        #     for item_name, cals, conf in detected_items:
        #         if freshness_label and "fresh" in freshness_label.lower():
        #             advice.append(f"{item_name}: Fresh — safe to eat. Suggested portion: 100–150g.")
        #         elif freshness_label and "stale" in freshness_label.lower():
        #             advice.append(f"{item_name}: Stale — avoid consuming.")
        #         else:
        #             advice.append(f"{item_name}: Freshness unclear — double-check manually.")
        #
        #         # Medical tailoring
        #         if "diabetes" in [x.lower() for x in profile.get("medical_conditions", [])]:
        #             if item_name.lower() in ["banana", "mango", "juice", "grapes"]:
        #                 advice.append(f"{item_name}: Limit portions due to diabetes.")
        #
        #     return advice
        #
        # final_advice = build_recommendation(detected_items, freshness_label, fit_data, profile)
        #
        # for a in final_advice:
        #     st.write("•", a)
        #

# ---------------------------
# Nutrition References (merged Info + Healthy Lifestyle)
# ---------------------------
elif page == "📚 Nutrition References":
    st.header("📚 Nutrition References & Healthy Lifestyle")
    st.write("Reference ranges, quick interpretation and lifestyle tips to support healthy choices.")

    st.subheader("Medical Reference Tables")
    st.markdown("*Blood Glucose (fasting)*")
    glucose_df = pd.DataFrame([
        {"Category": "Normal", "Fasting (mg/dL)": "< 100"},
        {"Category": "Prediabetes", "Fasting (mg/dL)": "100 – 125"},
        {"Category": "Diabetes", "Fasting (mg/dL)": "≥ 126"}
    ])
    st.table(glucose_df)

    st.markdown("*HbA1c (approx.)*")
    hba1c_df = pd.DataFrame([
        {"Category": "Normal", "HbA1c (%)": "< 5.7"},
        {"Category": "Prediabetes", "HbA1c (%)": "5.7 – 6.4"},
        {"Category": "Diabetes", "HbA1c (%)": "≥ 6.5"}
    ])
    st.table(hba1c_df)

    st.markdown("*Blood Pressure (adult)*")
    bp_df = pd.DataFrame([
        {"Category": "Normal", "Systolic (mm Hg)": "< 120", "Diastolic (mm Hg)": "< 80"},
        {"Category": "Elevated", "Systolic (mm Hg)": "120–129", "Diastolic (mm Hg)": "< 80"},
        {"Category": "Hypertension Stage 1", "Systolic (mm Hg)": "130–139", "Diastolic (mm Hg)": "80–89"},
        {"Category": "Hypertension Stage 2", "Systolic (mm Hg)": "≥ 140", "Diastolic (mm Hg)": "≥ 90"},
    ])
    st.table(bp_df)

    st.markdown("*BMI categories (adult)*")
    bmi_df = pd.DataFrame([
        {"Category": "Underweight", "BMI": "< 18.5"},
        {"Category": "Normal weight", "BMI": "18.5 – 24.9"},
        {"Category": "Overweight", "BMI": "25 – 29.9"},
        {"Category": "Obesity", "BMI": "≥ 30"}
    ])
    st.table(bmi_df)

    st.markdown("---")
    st.subheader("Healthy Lifestyle Tips")
    st.markdown("""
    - 🥗 Eat a varied, balanced diet — include vegetables, lean protein, whole grains and healthy fats.  
    - 🚰 Hydration — aim for regular water intake throughout the day.  
    - 🏃 Physical activity — target ~30 minutes per day (walking, cycling, dancing).  
    - 😴 Sleep — 7–9 hours per night supports recovery and metabolic health.  
    - 🧘 Stress — reduce with breathing, short meditations, or hobbies you enjoy.
    """)
    st.markdown("### Quick actionable tips")
    st.markdown("""
    - For diabetes: prioritise low-GI fruits (berries, apples) and monitor portions.  
    - For hypertension: reduce processed/salty foods and increase fresh produce.  
    - For kidney concerns: check potassium-rich foods with your clinician.  
    - Medication interactions: maintain consistent intake of vitamin-K foods if on warfarin; consult clinician for specifics.
    """)

elif page == "⌚ Fitbit Report":
    st.header("⌚ Fitbit Data & Weekly Overview")

    # ---------------------------
    # Today’s FITBIT data (from GitHub fallback)
    # ---------------------------
    st.subheader("📅 Today's Activity Summary")

    fit_data=get_fitbit_data_with_fallback()

    summary_df = pd.DataFrame({
        "Metric": [
            "Steps Today",
            "Calories Burned",
            "Heart Rate (bpm)",
            "Water Intake (ml)",
            "Sugar Intake (g)"
        ],
        "Value": [
            f"{fit_data['steps']}",
            f"{fit_data['calories']}",
            f"{fit_data['heart_rate']} bpm",
            f"{fit_data['water_ml']} ml",
            f"{fit_data['sugar_g']} g"
        ]
    })

    st.dataframe(summary_df, use_container_width=True, height=250)
    st.markdown("---")

    # ---------------------------
    # Weekly overview (dummy_fitbit_data)
    # ---------------------------
    st.subheader("📊 Weekly Fitness Overview")

    from fitbit_utils import get_dummy_fitbit_data

    df = get_dummy_fitbit_data(days=7)

    # Data table with highlights
    st.dataframe(df.style.highlight_max(axis=0, color='#a6f3a6'))

    # Weekly charts
    st.markdown("### 🏃 Steps Over the Week")
    st.line_chart(df.set_index("Date")["Steps"])

    st.markdown("### 🔥 Calories Burned Each Day")
    st.bar_chart(df.set_index("Date")["CaloriesBurned"])

    st.markdown("### ❤️ Average Heart Rate This Week")
    avg_hr = df["HeartRate"].mean()
    st.metric(label="Average Weekly Heart Rate (bpm)", value=f"{avg_hr:.0f}")

    st.success("✅ Great job! Keep maintaining your activity levels to match your calorie intake balance.")



