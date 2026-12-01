# app.py
import streamlit as st
import tempfile
import os

# -------------------- LOCAL IMPORTS --------------------
from database import create_tables
from auth import register_user, login_user
from plagiarism_system.combined_engine import analyze_text
from plagiarism_system.text_extractor import extract_text

# -------------------- INITIAL SETUP --------------------
create_tables()

st.set_page_config(
    page_title="AI Text & Plagiarism Detector",
    layout="centered"
)

# -------------------- SESSION STATE --------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

# ======================================================
# 🔐 AUTH SECTION
# ======================================================
if not st.session_state.logged_in:

    st.markdown(
        """
        <div style="text-align:center; margin-bottom:25px;">
            <h2>AI Text Origin & Plagiarism Detection System</h2>
            <p style="font-size:16px; color:#b0b0b0;">
                Analyze text to detect <b>Human-written</b>, <b>AI-generated</b>, or
                <b>Humanized AI</b> content and evaluate plagiarism risk using
                advanced NLP & Machine Learning.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("###  Key Features")
    st.markdown("""
    -  AI / Human Content Detection  
    -  Plagiarism Risk Analysis  
    -  Detailed classification distribution  
    -  Secure user authentication  
    """)

    st.markdown("---")
    st.title(" Login / Register")

    tab1, tab2 = st.tabs(["Login", "Register"])

    # ---------- LOGIN ----------
    with tab1:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_clicked = st.form_submit_button("Login")

            if login_clicked:
                user_id = login_user(username, password)
                if user_id:
                    st.session_state.logged_in = True
                    st.session_state.user_id = user_id
                    st.success("Logged in successfully")
                    st.rerun()
                else:
                    st.error("Invalid username or password")

    # ---------- REGISTER ----------
    with tab2:
        with st.form("register_form"):
            new_user = st.text_input("New Username")
            new_pass = st.text_input("New Password", type="password")
            register_clicked = st.form_submit_button("Register")

            if register_clicked:
                if register_user(new_user, new_pass):
                    st.success("Registration successful. Please login.")
                else:
                    st.error("Username already exists")

    st.stop()

# ======================================================
# 🧠 MAIN APPLICATION
# ======================================================
st.title(" AI Text Origin & Plagiarism Checker")
st.write(
    "Detect whether text is **Human / AI / Humanized AI** and check plagiarism risk."
)

input_type = st.radio(
    "Choose input type:",
    ["Paste Text", "Upload File (TXT / PDF)"]
)

text_input = ""

# ---------- PASTE TEXT ----------
if input_type == "Paste Text":
    text_input = st.text_area(
        "Paste your text here:",
        height=250,
        placeholder="Enter at least 50 characters..."
    )

# ---------- FILE UPLOAD ----------
else:
    uploaded_file = st.file_uploader(
        "Upload a TXT or PDF file",
        type=["txt", "pdf"]
    )

    if uploaded_file:
        try:
            # Get original extension
            file_extension = uploaded_file.name.split(".")[-1]

            # Create temp file WITH same extension
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=f".{file_extension}"
            ) as tmp:
                tmp.write(uploaded_file.getbuffer())
                temp_path = tmp.name

            # Extract text
            text_input = extract_text(temp_path)

            # Delete temp file
            os.remove(temp_path)

        except Exception as e:
            st.error(f"File error: {e}")

# -------------------- ANALYZE --------------------
if st.button("🔍 Analyze Text"):
    if not text_input or len(text_input.split()) < 20:
        st.warning("Please provide at least 20 meaningful words.")
    else:
        with st.spinner("Analyzing..."):
            result = analyze_text(text_input, is_file=False)
            st.session_state.analysis_result = result
        st.success("Analysis complete!")

# -------------------- SHOW RESULTS --------------------
result = st.session_state.analysis_result

if result and result.get("status") == "success":


    # ---------------- TEXT ORIGIN ----------------
    st.subheader(" Text Origin")
    st.write(
        f"**{result['text_origin']}** "
        f"(Confidence: {result['origin_confidence']}%)"
    )

    # Extract distribution values
    distribution = result["distribution"]
    human = distribution.get("Human", 0)
    ai = distribution.get("AI Generated", 0)
    humanized = distribution.get("Humanized AI", 0)

    st.divider()

    # ---------------- CONFIDENCE METRICS ----------------
    st.subheader("Confidence Distribution")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Human", f"{human:.2f}%")
        st.progress(int(human))

    with col2:
        st.metric("AI Generated", f"{ai:.2f}%")
        st.progress(int(ai))

    with col3:
        st.metric("Humanized AI", f"{humanized:.2f}%")
        st.progress(int(humanized))


    # ---------------- PIE CHART ----------------
        import matplotlib.pyplot as plt

    labels = ["Human", "AI Generated", "Humanized AI"]
    values = [human, ai, humanized]

    colors = ["#0278F6", "#559EEC", "#8AB8EA"]

    fig, ax = plt.subplots(figsize=(5,5))

    wedges, texts, autotexts = ax.pie(
        values,
        autopct='%1.1f%%',
        startangle=90,
        colors=colors,
        wedgeprops=dict(width=0.4),  # makes it a donut
        pctdistance=0.8,
        textprops={'fontsize':11}
    )

    ax.legend(
        wedges,
        labels,
        title="Classes",
        loc="center left",
        bbox_to_anchor=(1, 0.5)
    )

    ax.set_title("Origin Distribution", fontsize=14, fontweight="bold")

    ax.axis("equal")

    plt.tight_layout()

    st.pyplot(fig)

    st.divider()
    # ---------------- PLAGIARISM SECTION ----------------
    st.subheader(" Plagiarism Result")

    col4, col5 = st.columns(2)

    with col4:
        st.metric("Plagiarism Score", f"{result['plagiarism_percentage']}%")

    with col5:
        st.metric("Risk Level", result["risk_level"])

# -------------------- LOGOUT --------------------
st.markdown("---")
if st.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.analysis_result = None
    st.rerun()

st.caption("Built using NLP & Machine Learning | Project")

