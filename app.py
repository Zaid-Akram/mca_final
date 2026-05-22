import streamlit as st
import time
import auth
import os
from src.rag_backend import get_rag_response

# --- Page Config ---
st.set_page_config(page_title="AMU Admission Portal", page_icon="🎓", layout="wide")

# --- Load Custom CSS ---
def local_css(file_name):
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

local_css("style.css")

# --- Session State Initialization ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'is_guest' not in st.session_state:
    st.session_state['is_guest'] = False
if 'username' not in st.session_state:
    st.session_state['username'] = ''
if 'current_page' not in st.session_state:
    st.session_state['current_page'] = 'Login' 
if 'selected_faculty' not in st.session_state:
    st.session_state['selected_faculty'] = None
if 'messages' not in st.session_state:
    st.session_state['messages'] = [{"role": "assistant", "content": "Welcome to the AMU Admission AI Guide! How can I help you today?"}]
if 'show_reset' not in st.session_state:
    st.session_state['show_reset'] = False
if 'reset_username' not in st.session_state:
    st.session_state['reset_username'] = None

# --- Auth Actions ---
def handle_login(username, password):
    if auth.verify_user(username, password):
        st.session_state['logged_in'] = True
        st.session_state['username'] = username
        st.session_state['current_page'] = 'Home'
        db_history = auth.get_chat_history(username)
        if db_history: st.session_state['messages'] = db_history
        st.rerun()
    else: st.error("Invalid credentials.")

def logout():
    for key in list(st.session_state.keys()): del st.session_state[key]
    st.rerun()

def nav_to(page):
    st.session_state['current_page'] = page
    st.rerun()

# --- Shared UI Components ---
def render_sidebar():
    with st.sidebar:
        st.title("AMU Portal")
        st.markdown(f"👤 **{st.session_state['username'] or 'Guest'}**")
        st.divider()
        if st.button("🏠 Home", width="stretch"): nav_to('Home')
        if st.button("AI Assistant", width="stretch"): nav_to('Chat')
        if st.button(" Faculties", width="stretch"): nav_to('Faculties')
        if st.button(" Student Services", width="stretch"): nav_to('Services')
        if st.button(" Training & Placement", width="stretch"): nav_to('Placement')
        st.divider()
        if st.button("Logout"): logout()

# --- Page Renders ---

def render_login_signup():
    st.markdown("<h1 style='text-align: center; margin-top: 20px; color: #006633;'>🎓 AMU ADMISSION ASSISTANT</h1>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        tab1, tab2 = st.tabs(["Login", "Sign Up"])
        with tab1:
            u = st.text_input("Username", key="l_u")
            p = st.text_input("Password", type="password", key="l_p")
            if st.button("Log In", width="stretch"): handle_login(u, p)
            if st.button("Forgot Password?", width="stretch"):
                st.session_state['show_reset'] = True
                st.rerun()
        with tab2:
            u = st.text_input("Username", key="s_u")
            p = st.text_input("Password", type="password", key="s_p")
            p_confirm = st.text_input("Confirm Password", type="password", key="s_p_c")
            
            questions = [
                "What is your mother's maiden name?",
                "What was the name of your first pet?",
                "Which city were you born in?",
                "What was the name of your first school?",
                "What is your favorite book?"
            ]
            q = st.selectbox("Security Question", questions)
            a = st.text_input("Answer", key="s_a")
            
            if st.button("Sign Up", width="stretch"):
                if not u or not p or not a:
                    st.error("Please fill all fields.")
                elif p != p_confirm:
                    st.error("Passwords do not match.")
                elif auth.create_user(u, p, q, a): 
                    st.success("Account created! Please log in.")
                else: 
                    st.error("Username already exists or error creating account.")

def render_reset_password():
    st.markdown("<h1 style='text-align: center; color: #006633;'> Reset Password</h1>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        if not st.session_state['reset_username']:
            u = st.text_input("Enter your username")
            if st.button("Next"):
                if q := auth.get_security_question(u):
                    st.session_state['reset_username'] = u
                    st.rerun()
                else:
                    st.error("Username not found.")
        else:
            u = st.session_state['reset_username']
            q = auth.get_security_question(u)
            st.info(f"Security Question: {q}")
            ans = st.text_input("Your Answer", type="password")
            new_p = st.text_input("New Password", type="password")
            new_p_c = st.text_input("Confirm New Password", type="password")
            
            if st.button("Reset Password"):
                if new_p != new_p_c:
                    st.error("Passwords do not match.")
                elif auth.verify_security_answer(u, ans):
                    auth.reset_password(u, new_p)
                    st.success("Password reset successfully!")
                    time.sleep(2)
                    st.session_state['show_reset'] = False
                    st.session_state['reset_username'] = None
                    st.rerun()
                else:
                    st.error("Incorrect answer.")
        
        if st.button("Back to Login"):
            st.session_state['show_reset'] = False
            st.session_state['reset_username'] = None
            st.rerun()
        st.divider()
        if st.button("Continue as Guest", width="stretch"):
            st.session_state['is_guest'] = True
            st.session_state['current_page'] = 'Home'
            st.rerun()

def render_home_page():
    render_sidebar()
    st.markdown("<h1 style='text-align: center; margin-bottom: 0;'>Welcome to Aligarh Muslim University</h1>", unsafe_allow_html=True)
    
    # Reduced image size
    col_img1, col_img2, col_img3 = st.columns([1, 2, 1])
    with col_img2:
        st.image("amu_gate.png", width="stretch")
    
    st.markdown("""
    <div style="background: #fff3cd; border: 1px solid #ffeeba; padding: 10px; border-radius: 5px; margin: 20px 0;">
        <marquee style="color: #856404; font-weight: bold;">
            📢 Admission Session 2026-27: Application forms available! | 🗓️ PhD Extension | 🎓 Start Chatting with AI Assistant!
        </marquee>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])
    with col1:
        st.header("The Visionary: Sir Syed Ahmad Khan")
        st.write("""
        Sir Syed Ahmad Khan (1817-1898) was a legendary educator, social reformer, and the principal architect of the Aligarh Movement. 
        He was a visionary who recognized that the path to progress for the community lay in modern scientific education. 
        In 1875, he founded the Muhammadan Anglo-Oriental (MAO) College, which stood as a beacon of intellectual enlightenment and later evolved into the Aligarh Muslim University in 1920. 
        His philosophy focused on harmonizing traditional values with contemporary Western sciences, fostering a generation of scholars who played pivotal roles in India's struggle for independence and social modernization. 
        His legacy continues to inspire millions as a symbol of resilience, knowledge, and inclusive progress.
        """)
        
        st.header("University Heritage")
        st.write("""
        Aligarh Muslim University (AMU) is a premier central university that occupies a unique position in the Indian educational landscape. 
        Established with the aim of promoting intellectual and cultural synthesis, it has consistently maintained a reputation for academic excellence across diverse fields such as Science, Arts, Engineering, and Law. 
        The university is renowned for its residential character, where students from all corners of the globe live and learn together, embodying the spirit of "Aligarh Tehzeeb" (culture). 
        Over the decades, AMU has produced an illustrious list of alumni, including Bharat Ratna awardees, world-renowned scientists, and heads of states. 
        Its historic buildings and the massive Maulana Azad Library serve as a testament to its enduring commitment to the pursuit of truth and knowledge.
        """)
    with col2:
        st.markdown("""
        <div style="background: #ffffff; padding: 25px; border-radius: 15px; border: 2px solid #006633; box-shadow: 0 4px 12px rgba(0,0,0,0.05);">
            <h3 style="margin-top:0; color: #006633;">✉️ VC's Message</h3>
            <p style="font-style: italic; color: #333;">"Welcome to the 2026-27 Admission Session. We invite all aspiring students to become a part of this historic institution."</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🚀 Start Chatting", type="primary", width="stretch"):
            nav_to('Chat')

def render_faculties():
    render_sidebar()
    st.title("Faculties & Departments")
    
    faculties = {
        "Faculty of Science": ["Dept. of Computer Science", "Dept. of Physics", "Dept. of Chemistry", "Dept. of Mathematics"],
        "Faculty of Engineering": ["ZHCET", "Computer Engineering", "Mechanical Engineering", "Civil Engineering"],
        "Faculty of Arts": ["English", "Fine Arts", "Philosophy", "Linguistics"],
        "Faculty of Law": ["Department of Law"],
        "Faculty of Social Sciences": ["Economics", "Psychology", "History", "Sociology"]
    }
    
    col1, col2 = st.columns(2)
    for i, (faculty, depts) in enumerate(faculties.items()):
        with (col1 if i % 2 == 0 else col2):
            with st.expander(f"📚 {faculty}"):
                for dept in depts:
                    st.write(f"- {dept}")

def render_services():
    render_sidebar()
    st.title("Student Services")
    st.markdown("""
    - **Maulana Azad Library**: One of the largest libraries in Asia.
    - **Hall of Residence**: Student hostels with a rich residential culture.
    - **Proctor's Office**: Ensuring discipline and security on campus.
    - **Computer Centre**: Providing advanced computing facilities.
    """)
    if st.button("🏠 Back to Home"): nav_to('Home')

def render_placement():
    render_sidebar()
    st.title("Training & Placement")
    st.markdown("""
    The Training and Placement Office (TPO) acts as a bridge between the students and the industry. 
    Major recruiters include TCS, Wipro, Infosys, and more.
    - **ZHCET TPO**: Specialized placement cell for Engineering students.
    """)
    if st.button("🏠 Back to Home"): nav_to('Home')

def render_chat_interface():
    render_sidebar()
    st.markdown("<h1>🎓 AMU Admission AI</h1>", unsafe_allow_html=True)
    for m in st.session_state.messages:
        with st.chat_message(m["role"]): st.markdown(m["content"])
    if p := st.chat_input("Ask about admissions..."):
        st.session_state.messages.append({"role": "user", "content": p})
        if st.session_state['logged_in']: auth.save_message(st.session_state['username'], "user", p)
        with st.chat_message("user"): st.markdown(p)
        with st.chat_message("assistant"):
            status_placeholder = st.empty()
            status_placeholder.write("🤔 *Thinking...*")
            res = get_rag_response(p)
            status_placeholder.empty()
            st.markdown(res)
            st.session_state.messages.append({"role": "assistant", "content": res})
            if st.session_state['logged_in']: auth.save_message(st.session_state['username'], "assistant", res)

# --- Main Routing ---
if st.session_state['show_reset']:
    render_reset_password()
else:
    pages = {
        'Login': render_login_signup,
        'Home': render_home_page,
        'Chat': render_chat_interface,
        'Faculties': render_faculties,
        'Services': render_services,
        'Placement': render_placement
    }
    pages[st.session_state['current_page']]()
