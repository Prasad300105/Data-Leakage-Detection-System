import pickle
import pandas as pd
import streamlit as st
import os
from risk_scoring import calculate_risk
from llm_analyzer import analyze_context
from detector import detect_sensitive_entities, get_current_datetime
import detector
from emotion_detector import detect_emotion
from datetime import datetime
print(detector.__file__)

st.set_page_config(
    page_title="Data Leakage Detection System",
    layout="wide"
)

st.title("🔒 Data Leakage Detection System")

# Session state
if "action" not in st.session_state:
    st.session_state.action = None

if "popup_open" not in st.session_state:
    st.session_state.popup_open = False

if "entities" not in st.session_state:
    st.session_state.entities = []

if "risk_score" not in st.session_state:
    st.session_state.risk_score = 0

if "prediction" not in st.session_state:
    st.session_state.prediction = ""

if "llm_reason" not in st.session_state:
    st.session_state.llm_reason = ""

if "user_text" not in st.session_state:
    st.session_state.user_text = ""

if "sent_date" not in st.session_state:
    st.session_state.sent_date = ""

if "sent_time" not in st.session_state:
    st.session_state.sent_time = ""    

# Load model
with open("models/classifier.pkl", "rb") as f:
    model = pickle.load(f)


@st.dialog("⚠ Sensitive Information Detected")
def risk_popup():
    st.warning("Sensitive information was found in the message.")

    st.subheader("Detected Information")

    if st.session_state.entities:
        for entity in st.session_state.entities:
            st.write(
                f"{entity.get('type', 'Unknown')} : "
                f"{entity.get('value', 'N/A')}"
            )
    else:
        st.info("No detected entities")

    st.metric("Risk Score", st.session_state.risk_score)
    st.write(f"Emotion: {emotion}")
    st.write(f"**ML Classification:** {st.session_state.prediction}")
    st.write(f"**LLM Analysis:** {st.session_state.llm_reason}")
    st.write(f"**Sent Date:** {st.session_state.sent_date}")
    st.write(f"**Sent Time:** {st.session_state.sent_time }")
    col1, col2 = st.columns(2)

    with col1:
        if st.button("🚫 BLOCK MESSAGE", use_container_width=True):
            st.session_state.action = "Blocked"
            st.session_state.popup_open = False
            st.rerun()

    with col2:
        if st.button("✅ PROCEED ANYWAY", use_container_width=True):
            st.session_state.action = "Allowed"
            st.session_state.popup_open = False
            st.rerun()


user_text = st.text_area("Enter Text", height=150)

emotion = detect_emotion(user_text)
if st.button("Send"):
    if not user_text.strip():
        st.error("Please enter some text.")
        st.stop()
    now = datetime.now()
    st.session_state.sent_date = now.strftime("%Y-%m-%d")
    st.session_state.sent_time = now.strftime("%H:%M:%S")
    prediction = model.predict([user_text])[0]
    entities = detect_sensitive_entities(user_text)
    risk_score = calculate_risk(entities)
    llm_result = analyze_context(user_text)

    if llm_result["risk"] == "HIGH":
        keyword = (
            llm_result["reason"]
            .replace("Contains confidential term:", "")
            .strip()
        )
        entities.append({"type": "Sensitive Keyword", "value": keyword})

    st.session_state.user_text = user_text
    st.session_state.entities = entities
    st.session_state.risk_score = risk_score
    st.session_state.prediction = prediction
    st.session_state.llm_reason = llm_result["reason"]

    if risk_score > 0 or llm_result["risk"] == "HIGH":
        st.session_state.popup_open = True
    else:
        st.success("✅ Message Sent Successfully")
        st.info(
            f"""
            📅 **Sent Date:** {st.session_state.sent_date}

        🕒 **Sent Time:** {st.session_state.sent_time }
            """
        )

    log_data = pd.DataFrame([{
        "text": user_text,
        "classification": prediction,
        "risk_score": risk_score,
        "action": "Safe",
        "date": st.session_state.sent_date,
        "time": st.session_state.sent_time
    }])

    if not os.path.exists("logs.csv"):
        log_data.to_csv("logs.csv", index=False)
    else:
        log_data.to_csv("logs.csv", mode="a", header=False, index=False)

# Open popup
if st.session_state.popup_open:
    risk_popup()

# After popup action
if st.session_state.action == "Blocked":
    st.error("🚫 Transmission Blocked")
    st.write(f"**Blocked Date:** {st.session_state.sent_date}")
    st.write(f"**Blocked Time:** {st.session_state.sent_time }")
    log_data = pd.DataFrame([{
        "text": st.session_state.user_text,
        "classification": st.session_state.prediction,
        "risk_score": st.session_state.risk_score,
        "action": "Blocked",
        "date": st.session_state.sent_date,
        "time": st.session_state.sent_time
    }])

    if not os.path.exists("logs.csv"):
        log_data.to_csv("logs.csv", index=False)
    else:
        log_data.to_csv("logs.csv", mode="a", header=False, index=False)

    st.session_state.action = None

elif st.session_state.action == "Allowed":
    st.success("✅ Message Sent") 
    st.write(f"📅**Sent Date:** {st.session_state.sent_date}")
    st.write(f"🕒**Sent Time:** {st.session_state.sent_time }")
    log_data = pd.DataFrame([{
        "text": st.session_state.user_text,
        "classification": st.session_state.prediction,
        "risk_score": st.session_state.risk_score,
        "action": "Allowed",
        "date": st.session_state.sent_date,
        "time": st.session_state.sent_time
    }])

    if not os.path.exists("logs.csv"):
        log_data.to_csv("logs.csv", index=False)
    else:
        log_data.to_csv("logs.csv", mode="a", header=False, index=False)

    st.session_state.action = None
