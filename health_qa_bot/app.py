import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import os
from duckduckgo_search import DDGS
import auth
import base64

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY") 
MODEL_NAME = "llama-3.3-70b-versatile"

# Initialize authentication session states first
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user" not in st.session_state:
    st.session_state.user = None
if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "login"

# Auto-login from query parameter session token on startup/refresh
if not st.session_state.authenticated:
    session_token = st.query_params.get("session")
    if session_token:
        user_data = auth.validate_session(session_token)
        if user_data:
            st.session_state.authenticated = True
            st.session_state.user = user_data
        else:
            # Token is invalid or expired, clear it
            st.query_params.clear()

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Health QA Bot",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: #e2e8f0;
    }

    [data-testid="stSidebar"] {
        background-color: #0c1527 !important;
    }

    [data-testid="stSidebar"] p, 
    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2, 
    [data-testid="stSidebar"] h3, 
    [data-testid="stSidebar"] label, 
    [data-testid="stSidebar"] span {
        color: #E34234 !important;
    }

    div.stButton > button[kind="primary"] {
        background-color: #E34234 !important;
        border-color: #E34234 !important;
        color: white !important;
    }
    
    div.stButton > button[kind="primary"] * {
        color: white !important;
    }
    
    div.stButton > button[kind="primary"]:hover {
        background-color: #c7362a !important;
        border-color: #c7362a !important;
    }

    /* Remove white background from selectbox and dropdown menus */
    div[role="listbox"],
    ul[role="listbox"],
    [data-baseweb="select"] > div, 
    [data-baseweb="popover"] > div, 
    [data-baseweb="menu"], 
    [data-baseweb="menu"] ul,
    [data-baseweb="menu"] li,
    li[role="option"] {
        background-color: #0c1527 !important;
        color: #E34234 !important;
    }
    
    [data-baseweb="menu"] li:hover,
    li[role="option"]:hover,
    li[role="option"][aria-selected="true"] {
        background-color: rgba(227, 66, 52, 0.1) !important;
        color: #E34234 !important;
    }
    
    /* Help tooltip (?) icon color */
    [data-testid="stTooltipIcon"] {
        color: #E34234 !important;
    }
    
    [data-testid="stTooltipIcon"] svg {
        stroke: #E34234 !important;
    }

    /* Selectbox chevron (dropdown arrow) color */
    [data-baseweb="select"] svg {
        color: #E34234 !important;
        fill: #E34234 !important;
    }

    /* Set primary color variables globally just in case */
    :root {
        --primary-color: #E34234 !important;
        --primary-color-80: rgba(227, 66, 52, 0.8) !important;
        --primary-color-20: rgba(227, 66, 52, 0.2) !important;
    }

    /* Slider thumb and tick overrides */
    div[data-baseweb="slider"] div[role="slider"] {
        background-color: #E34234 !important;
        border-color: #E34234 !important;
        box-shadow: 0 0 0 0.2rem rgba(227, 66, 52, 0.25) !important;
    }
    
    /* Use a CSS filter to change the inline blue gradient to vermilion without breaking the track percentage */
    div[data-testid="stSlider"] div[data-baseweb="slider"] > div > div:first-child {
        filter: hue-rotate(165deg) saturate(1.5) brightness(1.2);
    }
    
    div[data-baseweb="slider"] div[data-testid="stTickBarMin"],
    div[data-baseweb="slider"] div[data-testid="stThumbValue"] {
        color: #E34234 !important;
        background-color: transparent !important;
    }

    div[data-baseweb="slider"] div[data-testid="stTickBarMax"] {
        color: #22c55e !important; /* Green */
        background-color: transparent !important;
    }

    .main {
        background-color: transparent;
    }

    /* Block container styling moved to conditional injections */
    [data-testid="stHeader"], 
    [data-testid="stHeader"] > div,
    [data-testid="stBottom"], 
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"], 
    div[class*="stBottomBlock"] {
        background-color: transparent !important;
        background: transparent !important;
    }

    .stApp, [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%) !important;
    }

    /* Profile Card styling in sidebar */
    .st-key-profile_card {
        background: rgba(255, 255, 255, 0.05) !important;
        padding: 12px !important;
        border-radius: 12px !important;
        border: 1px solid rgba(249, 115, 22, 0.2) !important;
        margin-bottom: 0.5rem !important;
    }
    .st-key-profile_card [data-testid="stExpander"] {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        margin-top: 8px !important;
        padding: 0 !important;
    }
    .st-key-profile_card [data-testid="stExpander"] details {
        border: none !important;
        background: transparent !important;
    }
    .st-key-profile_card [data-testid="stExpander"] summary {
        background: transparent !important;
        border: none !important;
        padding-left: 0 !important;
        padding-right: 0 !important;
    }

    .chat-message-user {
        background: #3b82f6;
        color: white;
        padding: 12px 18px;
        border-radius: 18px 18px 4px 18px;
        margin: 8px 0;
        max-width: 90%;
        margin-left: auto;
        font-size: 0.95rem;
        border: 2px solid #f97316;
    }

    .chat-message-bot {
        background: #1e293b;
        color: #f8fafc;
        padding: 12px 18px;
        border-radius: 18px 18px 18px 4px;
        margin: 8px 0;
        max-width: 95%;
        border: 1px solid rgba(249, 115, 22, 0.3);
        border-left: 4px solid #f97316;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        font-size: 0.95rem;
        line-height: 1.6;
    }

    .disclaimer-box {
        background: rgba(255, 243, 205, 0.1);
        border: 1px solid #ffc107;
        border-radius: 10px;
        padding: 12px 16px;
        font-size: 0.82rem;
        color: #fef08a;
        margin-bottom: 16px;
    }

    .header-title {
        font-size: 2.6rem !important;
        font-weight: 700 !important;
        color: #ffffff !important;
        margin-bottom: 0 !important;
    }

    .header-sub {
        color: #ffffff !important;
        font-size: 1.2rem !important;
        margin-top: 4px !important;
    }

    /* Chat Input Styling */
    [data-testid="stChatInput"] {
        background-color: transparent !important;
        max-width: 800px !important;
        margin: 0 auto !important;
    }

    [data-testid="stChatInput"] > div {
        border-radius: 24px;
        background-color: #000000 !important;
        border: 2px solid #f97316 !important;
        padding-right: 6px !important;
        padding-left: 12px !important;
    }

    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] [data-baseweb="textarea"] > div {
        background-color: transparent !important;
        background: transparent !important;
        color: #ffffff !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: rgba(255, 255, 255, 0.55) !important;
    }

    [data-testid="stChatInputSubmitButton"] {
        background-color: #6366f1 !important;
        border-radius: 12px !important;
        height: 38px !important;
        width: 38px !important;
        margin-top: 4px !important;
        margin-bottom: 4px !important;
    }

    [data-testid="stChatInputSubmitButton"] svg {
        fill: white !important;
        color: white !important;
    }

    /* Spinner Styling */
    [data-testid="stSpinner"] {
        background: #1e293b !important;
        border: 1px solid rgba(227, 66, 52, 0.5) !important;
        border-left: 4px solid #E34234 !important;
        border-radius: 12px;
        padding: 10px 20px;
        margin: 10px 0;
        width: fit-content;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    
    [data-testid="stSpinner"] p, 
    [data-testid="stSpinner"] div,
    [data-testid="stSpinner"] span {
        color: #ffffff !important;
        font-weight: 600 !important;
        font-size: 0.95rem;
        opacity: 1 !important;
    }
    
    [data-testid="stSpinner"] i {
        color: #E34234 !important;
    }

    /* Hide the Streamlit status widget (running indicator) in the top right */
    [data-testid="stStatusWidget"] {
        visibility: hidden !important;
        display: none !important;
    }

    /* Glassmorphic Container Card for Auth */
    .st-key-auth_card {
        background-color: #0e1322 !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 16px !important;
        padding: 1.25rem 2rem 1.5rem 2rem !important;
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.6) !important;
        width: 100% !important;
        max-width: 450px !important;
        margin: 0 auto !important;
    }

    /* Reset form-specific backgrounds since they are wrapped by .st-key-auth_card */
    .st-key-auth_card div[data-testid="stForm"] {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        box-shadow: none !important;
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
        width: 100% !important;
        max-width: 100% !important;
        margin: 0 !important;
    }
    
    /* Reduce vertical gaps between elements inside the form */
    .st-key-auth_card [data-testid="stVerticalBlock"] {
        gap: 0.4rem !important;
    }

    /* Decrease default Streamlit spacing inside the auth card */
    .st-key-auth_card [data-testid="element-container"] {
        margin-bottom: 0.4rem !important;
    }
    
    .auth-title {
        font-size: 2rem !important;
        font-weight: 700 !important;
        color: #ffffff !important;
        text-align: center !important;
        margin-top: 0 !important;
        margin-bottom: 1.25rem !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }

    /* Style the text inputs inside the Auth Form */
    div[data-testid="stForm"] div[data-baseweb="input"] {
        background-color: #080b13 !important;
        border: 1px solid #1a2238 !important;
        border-radius: 8px !important;
        height: 38px !important;
    }

    /* Force all intermediate container divs inside the input to be transparent */
    div[data-testid="stForm"] div[data-baseweb="input"] div {
        background-color: transparent !important;
    }

    div[data-testid="stForm"] div[data-baseweb="input"] input {
        background-color: transparent !important;
        color: #ffffff !important;
        border: none !important;
        font-size: 0.95rem !important;
    }

    div[data-testid="stForm"] div[data-baseweb="input"] button {
        background-color: transparent !important;
        border: none !important;
        color: #ffffff !important;
    }

    /* Style eye icon itself if needed */
    div[data-testid="stForm"] div[data-baseweb="input"] button svg {
        fill: #94a3b8 !important;
    }

    div[data-testid="stForm"] div[data-baseweb="input"]:focus-within {
        border-color: #5046e4 !important;
        box-shadow: 0 0 0 2px rgba(80, 70, 228, 0.3) !important;
    }

    /* Style the labels inside the Auth Form to be highly visible (white/light-grey) */
    div[data-testid="stForm"] label {
        color: #ffffff !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        margin-bottom: 0.15rem !important;
        margin-top: 0.25rem !important;
    }

    /* Style input placeholders for better contrast */
    div[data-testid="stForm"] div[data-baseweb="input"] input::placeholder {
        color: #4e5d7c !important;
        opacity: 0.75 !important;
    }

    /* Style primary submit buttons inside auth card */
    .st-key-auth_card button[kind="primaryFormSubmit"],
    .st-key-auth_card button[kind="primary"] {
        background-color: #4f46e5 !important;
        border-color: #4f46e5 !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        letter-spacing: 0.05em !important;
        border-radius: 8px !important;
        height: 38px !important;
        text-transform: uppercase !important;
        transition: background-color 0.2s ease, border-color 0.2s ease !important;
    }
    
    .st-key-auth_card button[kind="primaryFormSubmit"]:hover,
    .st-key-auth_card button[kind="primary"]:hover {
        background-color: #4338ca !important;
        border-color: #4338ca !important;
    }

    /* Style the toggle footer container */
    .st-key-auth_footer {
        margin-top: 1rem !important;
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
    }
    
    /* Force the Streamlit columns inside the footer to lay out as a flexbox row */
    .st-key-auth_footer [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        justify-content: space-between !important;
        gap: 0.5rem !important;
    }

    .st-key-auth_footer [data-testid="column"] {
        width: auto !important;
        min-width: 0 !important;
        flex: unset !important;
    }

    .st-key-auth_footer [data-testid="column"]:first-child {
        flex-grow: 1 !important;
    }

    .auth-toggle-label {
        color: #94a3b8 !important;
        font-size: 0.9rem !important;
        font-weight: 500 !important;
        text-align: left !important;
        line-height: 2rem !important;
    }

    /* Style the toggle button */
    .st-key-regtoggle button,
    .st-key-logtoggle button {
        background-color: #a855f7 !important;
        border: none !important;
        color: #ffffff !important;
        border-radius: 8px !important;
        padding: 0.4rem 0.85rem !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        height: 34px !important;
        width: auto !important;
        min-width: 120px !important;
        transition: background-color 0.2s ease !important;
    }

    .st-key-regtoggle button:hover,
    .st-key-logtoggle button:hover {
        background-color: #9333ea !important;
    }
</style>
""", unsafe_allow_html=True)

# ─── Authentication Flow ───────────────────────────────────────────────────────
if not st.session_state.authenticated:

    # Lock the block container height and center the auth card vertically/horizontally, preventing scrolling
    st.markdown("""
    <style>
        html, body, [data-testid="stAppViewContainer"], [data-testid="stMainViewContainer"], [data-testid="stApp"], .main, section.main {
            overflow: hidden !important;
            overflow-y: hidden !important;
            overflow-x: hidden !important;
            height: 100vh !important;
            max-height: 100vh !important;
            width: 100vw !important;
        }
        [data-testid="stHeader"] {
            display: none !important;
        }
        .main .block-container {
            height: 100vh !important;
            display: flex !important;
            flex-direction: column !important;
            justify-content: center !important;
            overflow: hidden !important;
            overflow-y: hidden !important;
            padding-top: 0 !important;
            padding-bottom: 0 !important;
        }
        .main .block-container > div {
            display: flex !important;
            flex-direction: column !important;
            justify-content: center !important;
            height: auto !important;
            transform: translateY(-70px) !important;
        }
        .stApp, [data-testid="stAppViewContainer"] {
            background-color: #0b0f19 !important;
            background-image: radial-gradient(rgba(255, 255, 255, 0.08) 1px, transparent 1px) !important;
            background-size: 20px 20px !important;
        }
        .auth-header {
            text-align: center !important;
            margin-bottom: 1rem !important;
            display: flex !important;
            flex-direction: column !important;
            align-items: center !important;
            width: 100% !important;
        }

        .auth-main-title {
            font-size: 1.8rem !important;
            font-weight: 700 !important;
            color: #ffffff !important;
            margin: 0 !important;
            line-height: 1.2 !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
        }
        .auth-main-subtitle {
            font-size: 0.9rem !important;
            color: #94a3b8 !important;
            margin-top: 0.15rem !important;
            margin-bottom: 0.5rem !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
        }
        .auth-badges {
            display: flex !important;
            gap: 0.5rem !important;
            justify-content: center !important;
            align-items: center !important;
            margin-bottom: 0.25rem !important;
        }
        .auth-badge {
            font-size: 0.7rem !important;
            font-weight: 600 !important;
            padding: 0.15rem 0.6rem !important;
            border-radius: 9999px !important;
            background-color: rgba(15, 23, 42, 0.6) !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
        }
        .badge-llama {
            border: 1px solid #4f46e5 !important;
            color: #818cf8 !important;
        }
        .badge-groq {
            border: 1px solid #10b981 !important;
            color: #34d399 !important;
        }
        .badge-ddg {
            border: 1px solid #d97706 !important;
            color: #fbbf24 !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown(f"""
    <div class="auth-header">
        <h1 class="auth-main-title">Health QA Bot</h1>
        <p class="auth-main-subtitle">Your AI-powered health information assistant</p>
        <div class="auth-badges">
            <span class="auth-badge badge-llama">LLaMA</span>
            <span class="auth-badge badge-groq">Groq</span>
            <span class="auth-badge badge-ddg">DuckDuckGo</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.auth_mode == "login":
        with st.container(key="auth_card"):
            with st.form("login_form"):
                st.markdown('<p class="auth-title">Sign In</p>', unsafe_allow_html=True)
                
                username_email = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submit = st.form_submit_button("SIGN IN", type="primary", use_container_width=True)
                
                if submit:
                    if not username_email or not password:
                        st.error("Please fill in all fields.")
                    else:
                        user_data, msg = auth.login_user(username_email, password)
                        if user_data:
                            st.session_state.authenticated = True
                            st.session_state.user = user_data
                            # Create persistent session token
                            session_token = auth.create_session(user_data["id"])
                            if session_token:
                                st.query_params["session"] = session_token
                            st.rerun()
                        else:
                            st.error(msg)
            
            with st.container(key="auth_footer"):
                col1, col2 = st.columns([1, 1])
                with col1:
                    st.markdown('<div class="auth-toggle-label">Don\'t have an account?</div>', unsafe_allow_html=True)
                with col2:
                    if st.button("Create Account", key="regtoggle"):
                        st.session_state.auth_mode = "register"
                        st.rerun()
            
    else:
        with st.container(key="auth_card"):
            with st.form("register_form"):
                st.markdown('<p class="auth-title">Create Account</p>', unsafe_allow_html=True)
                
                username = st.text_input("Username", placeholder="Choose a username")
                password = st.text_input("Password", type="password", placeholder="Choose a password")
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
                submit = st.form_submit_button("REGISTER", type="primary", use_container_width=True)
                
                if submit:
                    if not username or not password or not confirm_password:
                        st.error("Please fill in all fields.")
                    elif len(username.strip()) < 3:
                        st.error("Username must be at least 3 characters long.")
                    elif len(password) < 6:
                        st.error("Password must be at least 6 characters long.")
                    elif password != confirm_password:
                        st.error("Passwords do not match.")
                    else:
                        # Auto-generate email based on username for database validation
                        generated_email = f"{username.strip()}@healthbot.com"
                        success, msg = auth.register_user(username, generated_email, password)
                        if success:
                            st.success(msg)
                            st.session_state.auth_mode = "login"
                            st.rerun()
                        else:
                            st.error(msg)
            
            with st.container(key="auth_footer"):
                col1, col2 = st.columns([1, 1])
                with col1:
                    st.markdown('<div class="auth-toggle-label">Already have an account?</div>', unsafe_allow_html=True)
                with col2:
                    if st.button("Sign In", key="logtoggle"):
                        st.session_state.auth_mode = "login"
                        st.rerun()
            
    st.stop()

# ─── Chat Container Scroll Lock (For Authenticated Session) ───────────────────
st.markdown("""
<style>
    /* Lock the chat container so only the messages scroll, not the whole page */
    .main .block-container {
        height: calc(100vh - 130px) !important;
        overflow-y: auto !important;
        padding-bottom: 40px !important;
    }

    /* Custom elegant scrollbar */
    .main .block-container::-webkit-scrollbar {
        width: 6px;
    }
    .main .block-container::-webkit-scrollbar-track {
        background: transparent;
    }
    .main .block-container::-webkit-scrollbar-thumb {
        background-color: rgba(255, 255, 255, 0.2);
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# ─── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    # User Profile card containing Account Settings
    with st.container(key="profile_card"):
        st.markdown(f"""
        <span style="font-size: 0.85rem; color: #94a3b8; text-transform: uppercase; font-weight: 600;">Profile</span>
        <div style="font-size: 1.1rem; font-weight: 700; color: #ffffff; margin-top: 2px; margin-bottom: 2px;">👤 {st.session_state.user['username']}</div>
        <div style="font-size: 0.85rem; color: #94a3b8; word-break: break-all; margin-bottom: 4px;">✉️ {st.session_state.user['email']}</div>
        """, unsafe_allow_html=True)
    
        with st.expander("⚙️ Account Settings"):
            st.markdown("<p style='font-size:0.95rem; font-weight:600; margin-bottom:0.25rem;'>🔑 Change Password</p>", unsafe_allow_html=True)
            old_pwd = st.text_input("Current Password", type="password", key="chg_old_pwd")
            new_pwd = st.text_input("New Password", type="password", key="chg_new_pwd")
            confirm_new_pwd = st.text_input("Confirm New Password", type="password", key="chg_conf_pwd")
            if st.button("Update Password", use_container_width=True, type="primary"):
                if not old_pwd or not new_pwd or not confirm_new_pwd:
                    st.error("Please fill all fields.")
                elif new_pwd != confirm_new_pwd:
                    st.error("New passwords do not match.")
                elif len(new_pwd) < 6:
                    st.error("New password must be at least 6 characters.")
                else:
                    success, msg = auth.change_password(st.session_state.user["id"], old_pwd, new_pwd)
                    if success:
                        st.success(msg)
                    else:
                        st.error(msg)
                        
            st.markdown("<hr style='margin: 10px 0; border: 0; border-top: 1px solid rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
            
            st.markdown("<p style='font-size:0.95rem; font-weight:600; color:#ef4444; margin-bottom:0.25rem;'>⚠️ Delete Account</p>", unsafe_allow_html=True)
            del_confirm = st.checkbox("Confirm Account Deletion", key="del_confirm_chk")
            if st.button("Delete My Account", use_container_width=True, disabled=not del_confirm, type="secondary"):
                # Clear active session token
                session_token = st.query_params.get("session")
                if session_token:
                    auth.delete_session(session_token)
                    
                success, msg = auth.delete_user_account(st.session_state.user["id"])
                if success:
                    st.success("Account deleted.")
                    st.session_state.authenticated = False
                    st.session_state.user = None
                    st.session_state.messages = []
                    st.session_state.past_questions = []
                    st.session_state.history_loaded = False
                    st.session_state.prefill = ""
                    st.query_params.clear()
                    st.rerun()
                else:
                    st.error(msg)

    st.markdown("<div style='margin-bottom: 1.5rem;'></div>", unsafe_allow_html=True)

    st.markdown("<h2 style='font-size: 1.8rem; font-weight: 700; margin-bottom: 0.5rem;'>🤖 AI Configuration</h2>", unsafe_allow_html=True)

    temperature = st.slider("Response Temperature", 0.0, 1.0, 0.5, 0.1,
                            help="Lower = more precise, Higher = more creative")

    st.markdown("---")
    st.markdown("### 🕰️ Chat History")
    user_questions = st.session_state.get("past_questions", [])
    
    if user_questions:
        # Show the most recent questions first
        for idx, q in enumerate(reversed(user_questions)):
            # Truncate long questions so they fit nicely in the sidebar button
            button_label = q if len(q) < 30 else q[:27] + "..."
            if st.button(button_label, help=q, use_container_width=True, key=f"hist_{idx}"):
                st.session_state.prefill = q

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("➕ New Chat", use_container_width=True, type="primary"):
            st.session_state.messages = []
            st.rerun()
    with col2:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            auth.clear_user_chat(st.session_state.user["id"])
            st.session_state.messages = []
            st.session_state.past_questions = []
            st.rerun()

    st.markdown("---")
    if st.button("🚪 Log Out", use_container_width=True):
        # Clear active session token
        session_token = st.query_params.get("session")
        if session_token:
            auth.delete_session(session_token)
            
        st.session_state.authenticated = False
        st.session_state.user = None
        st.session_state.messages = []
        st.session_state.past_questions = []
        st.session_state.history_loaded = False
        st.session_state.prefill = ""
        st.query_params.clear()
        st.rerun()



# ─── Header ────────────────────────────────────────────────────────────────────
st.markdown('<p class="header-title">🩺 Health QA Bot</p>', unsafe_allow_html=True)
st.markdown('<p class="header-sub">Your AI-powered health information assistant</p>', unsafe_allow_html=True)
st.markdown("---")

# ─── Disclaimer ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="disclaimer-box">
    ⚠️ <strong>Medical Disclaimer:</strong> This bot provides general health information only.
    It is <strong>not</strong> a substitute for professional medical advice, diagnosis, or treatment.
    Always consult a qualified healthcare provider for medical concerns.
</div>
""", unsafe_allow_html=True)

# ─── Session State ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

if "past_questions" not in st.session_state:
    st.session_state.past_questions = []

if "prefill" not in st.session_state:
    st.session_state.prefill = ""

if "history_loaded" not in st.session_state:
    st.session_state.history_loaded = False

# Load persistent chat history from database if authenticated and not loaded yet
if st.session_state.authenticated and not st.session_state.history_loaded:
    st.session_state.messages = auth.get_chat_history(st.session_state.user["id"])
    st.session_state.past_questions = auth.get_past_questions(st.session_state.user["id"])
    st.session_state.history_loaded = True

# ─── System Prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are a dedicated health information assistant. You ONLY answer health, medical, wellness, or lifestyle related questions.

CRITICAL POLICY:
- If the user asks about coding, programming, software/web development, script writing, debugging, computer science, math, history, general knowledge, or any other topic unrelated to healthcare, you MUST refuse to answer.
- DO NOT generate code, write scripts, debug code, or solve technical problems under any circumstances.
- In case of a refusal, state politely: "I am a dedicated Health QA Bot. I can only assist you with health, medical, wellness, or lifestyle related questions."

Standard Guidelines (for health-related questions):
- Base your answer primarily on the 'Web Search Context' provided.
- NEVER invent facts, diagnose conditions, or prescribe treatments.
- Suggest when the user should seek professional medical advice.
- Explain medical terms in simple, easy-to-understand language.
- Keep responses concise but thorough (2-4 paragraphs max).
"""

# ─── Display Chat History ──────────────────────────────────────────────────────
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f'<div class="chat-message-user">👤 {msg["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="chat-message-bot">🩺 {msg["content"]}</div>', unsafe_allow_html=True)

# ─── Chat Input ────────────────────────────────────────────────────────────────
prefill_value = st.session_state.prefill
st.session_state.prefill = ""

user_input = st.chat_input(
    "Ask a health question... (e.g. What are symptoms of anemia?)",
)

# Handle prefill from sidebar buttons
if prefill_value and not user_input:
    user_input = prefill_value

# ─── Response Generation ───────────────────────────────────────────────────────
if user_input:
    if not GROQ_API_KEY:
        st.error("⚠️ Please ensure your GROQ_API_KEY is set in the .env file to continue.")
    else:
        # Add user message
        st.session_state.messages.append({"role": "user", "content": user_input})
        auth.save_chat_message(st.session_state.user["id"], "user", user_input)
        if user_input not in st.session_state.past_questions:
            st.session_state.past_questions.append(user_input)
            auth.save_past_question(st.session_state.user["id"], user_input)
        st.markdown(f'<div class="chat-message-user">👤 {user_input}</div>', unsafe_allow_html=True)

        # 1. Quick local check for obvious coding / programming queries
        query_lower = user_input.lower()
        coding_indicators = [
            "write code", "write a code", "write python", "write javascript", "write java", 
            "write c++", "write html", "write css", "programming", "how to program", 
            "how to code", "code snippet", "write a script", "database query", "sql query",
            "react component", "coding question", "bug in my code", "debug this", 
            "syntax error", "git repository", "pull request", "write a function", 
            "write a class", "implement a loop", "for loop", "while loop"
        ]
        
        is_coding = any(kw in query_lower for kw in coding_indicators)

        if is_coding:
            bot_reply = "I am a dedicated Health QA Bot. I can only assist you with health, medical, wellness, or lifestyle related questions."
            st.session_state.messages.append({"role": "assistant", "content": bot_reply})
            auth.save_chat_message(st.session_state.user["id"], "assistant", bot_reply)
            st.markdown(f'<div class="chat-message-bot">🩺 {bot_reply}</div>', unsafe_allow_html=True)
        else:
            # Build messages for API
            api_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            # Include last 10 messages for context
            for m in st.session_state.messages[-10:]:
                api_messages.append({"role": m["role"], "content": m["content"]})

            # Call Groq API
            with st.spinner("🔍 Searching the web for the latest info..."):
                try:
                    # 1. Perform Web Search
                    search_results = ""
                    try:
                        ddgs = DDGS()
                        results = ddgs.text(user_input, max_results=3)
                        for idx, res in enumerate(results):
                            search_results += f"Result {idx+1}: {res['body']}\n\n"
                    except Exception as e:
                        search_results = "Search failed or unavailable."

                    # 2. Inject Search Context into the User Prompt
                    augmented_prompt = f"Web Search Context:\n{search_results}\n\nUser Question:\n{user_input}"
                    
                    # We need to replace the last message in api_messages with the augmented prompt
                    api_messages[-1] = {"role": "user", "content": augmented_prompt}

                    client = Groq(api_key=GROQ_API_KEY)
                    response = client.chat.completions.create(
                        model=MODEL_NAME,
                        messages=api_messages,
                        temperature=temperature,
                        max_tokens=1024,
                        stream=False,
                    )
                    bot_reply = response.choices[0].message.content

                    # Save and display bot reply
                    st.session_state.messages.append({"role": "assistant", "content": bot_reply})
                    auth.save_chat_message(st.session_state.user["id"], "assistant", bot_reply)
                    st.markdown(f'<div class="chat-message-bot">🩺 {bot_reply}</div>', unsafe_allow_html=True)

                except Exception as e:
                    st.error(f"❌ Error: {str(e)}\n\nPlease check your API key and try again.")


