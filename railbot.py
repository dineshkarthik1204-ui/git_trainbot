import os
import streamlit as st
from google import genai
from google.genai import types
from dotenv import load_dotenv
import time
import random

# =========================================================
# 1. CONFIGURATION & ENV
# =========================================================
load_dotenv()

st.set_page_config(
    page_title="Railway Info Assistant",
    page_icon="🚆",
    layout="centered"
)

# =========================================================
# 2. CUSTOM UI STYLING (UNCHANGED + NEW SMALL UI TWEAKS)
# =========================================================
st.markdown("""
<style>
.stApp {
    background: linear-gradient(rgba(255, 255, 255, 0.85), rgba(255, 255, 255, 0.85)),
                url("https://images.unsplash.com/photo-1474487056217-746f88a0c763?q=80&w=2000&auto=format&fit=crop");
    background-size: cover;
    background-attachment: fixed;
}
.main-title {
    color: #1E3A8A;
    font-family: 'Helvetica Neue', sans-serif;
    font-weight: 800;
    text-align: center;
    padding: 20px;
    background: rgba(255, 255, 255, 0.75);
    border-radius: 15px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}
div.stButton > button {
    background-color: #1E3A8A;
    color: white;
    border-radius: 20px;
    width: 100%;
    transition: all 0.3s ease;
    font-weight: bold;
}
div.stButton > button:hover {
    background-color: #3B82F6;
    transform: scale(1.05);
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. API SETUP (UNCHANGED)
# =========================================================
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("⚠️ API Key missing! Please check your .env file.")
    st.stop()

client = genai.Client(api_key=API_KEY)

# =========================================================
# 4. SYSTEM INSTRUCTIONS (UNCHANGED)
# =========================================================
SYSTEM_INSTRUCTIONS = """
ROLE: AI-based Railway Information Assistant (2026 Edition).
TASK: ONLY explain railway station and passenger processes.

CHAIN-OF-THOUGHT PROCESS:
1. ANALYZE: Is the user asking for an explanation or a transaction?
2. VALIDATE: If about fares, PNR, booking, live status → REFUSE.
3. EXECUTE: Provide a clear explanation using bullet points.

STRICT RULES:
- NO fare calculation
- NO PNR / seat availability
- NO live train tracking
- NO booking or external links
- Assume user is a first-time traveler

REFUSAL RESPONSE:
"I cannot help with booking, fares, or live train details, but I can explain the related station rules or boarding procedures."
"""

def init_chat():
    return client.chats.create(
        model = "models/gemini-flash-latest",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTIONS,
            temperature=0.3,
            top_p=0.95,
            max_output_tokens=1024,
        )
    )

if "chat_session" not in st.session_state:
    st.session_state.chat_session = init_chat()

if "messages" not in st.session_state:
    st.session_state.messages = []

# =========================================================
# --- NEW --- STATIC STATION DATA FOR ROUTES / PLATFORMS
# =========================================================
STATION_DATA = {
    "chennai central": {"platforms": 12, "routes": 5},
    "bangalore city": {"platforms": 10, "routes": 4},
    "hyderabad": {"platforms": 8, "routes": 4},
    "mumbai cst": {"platforms": 18, "routes": 6},
    "delhi ndls": {"platforms": 16, "routes": 7}
}

# =========================================================
# 5. RESPONSE FUNCTIONS (MODIFIED)
# =========================================================
def ask_assistant(prompt):
    try:
        return st.session_state.chat_session.send_message(prompt).text
    except Exception as e:
        if "closed" in str(e).lower():
            st.session_state.chat_session = init_chat()
            return st.session_state.chat_session.send_message(prompt).text
        return "⚠️ Temporary system issue. Please try again."

# --- NEW ---
def ask_bot_with_static(user_input):
    query = user_input.lower()
    # Check for station data
    for station, info in STATION_DATA.items():
        if station in query:
            if "platform" in query:
                return f"🏟️ {station.title()} has {info['platforms']} platforms."
            if "route" in query:
                return f"🚉 {station.title()} is connected via {info['routes']} major routes."
    # Fallback to AI explanation
    return ask_assistant(user_input)

# --- NEW --- Train animation before showing answer
def show_train_animation():
    placeholder = st.empty()
    train_positions = ["🚆      ", "  🚆    ", "    🚆  ", "      🚆"]
    for _ in range(8):  # 8 frames
        placeholder.markdown(random.choice(train_positions))
        time.sleep(0.15)
    placeholder.empty()  # remove train after animation

def process_response(user_input):
    st.session_state.messages.append({"role": "user", "content": user_input})
    show_train_animation()  # play train moving
    answer = ask_bot_with_static(user_input)
    st.session_state.messages.append({"role": "assistant", "content": answer})

# =========================================================
# 6. MAIN UI (UNCHANGED + SUBMIT BUTTON ICON)
# =========================================================
st.markdown("<h1 class='main-title'>🚆 Railway Information Assistant</h1>", unsafe_allow_html=True)
st.markdown("I can explain platform rules, facilities, boarding steps, and static station info like routes or platforms.")
st.write("---")

# Sidebar
st.sidebar.header("📌 Suggested Topics")
COMMON_DOUBTS = [
    "How do I use the Foot Over Bridge (FOB)?",
    "What is the rule for Platform Tickets?",
    "Where can I find the cloakroom for my bags?",
    "What are the rules for senior citizen boarding?",
    "Can I use the waiting hall with a general ticket?"
]
selected_doubt = st.sidebar.selectbox(
    "Choose a common question:",
    ["-- Select --"] + COMMON_DOUBTS
)

# Buttons
st.subheader("ℹ️ Common Passenger Doubts")
PREDEFINED_BUTTONS = [
    "What is the difference between General and Reserved tickets?",
    "When should passengers reach the platform before boarding?",
    "What facilities are available at a railway station?"
]

col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🚆 🎫 Ticket Types"):
        process_response(PREDEFINED_BUTTONS[0])
with col2:
    if st.button("🚆 ⏰ Boarding Time"):
        process_response(PREDEFINED_BUTTONS[1])
with col3:
    if st.button("🚆 🏪 Station Facilities"):
        process_response(PREDEFINED_BUTTONS[2])

# Sidebar selection handler
if selected_doubt != "-- Select --":
    process_response(selected_doubt)

# Chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input with train emoji on submit
if prompt := st.chat_input("Ask about station rules or boarding..."):
    process_response(prompt)
    st.rerun()

# =========================================================
# 7. FOOTER
# =========================================================
st.markdown("---")
st.caption("Disclaimer: This AI assistant provides general railway guidance only.")

