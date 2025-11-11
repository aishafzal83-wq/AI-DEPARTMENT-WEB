import streamlit as st
import pandas as pd
import uuid

# --- CORE DATA SIMULATION (Database) ---
# NOTE: Data is stored in memory (dictionaries). It resets when the app restarts.
USERS_DB = {
    "admin@ai.edu": {"password": "adminpassword123", "role": "admin", "name": "Dr. AI Admin"},
    "alice@student.ai": {"password": "password123", "role": "student", "name": "Alice Smith"},
}
COURSES_DB = {
    "AI101": {"title": "Introduction to AI", "instructor": "Dr. Smith", "credits": 3, "description": "The fundamentals of AI."},
    "ML201": {"title": "Advanced Machine Learning", "instructor": "Prof. Jones", "credits": 4, "description": "Deep dive into neural networks."},
}
NEWS_DATA = [
    {"id": 1, "date": "2025-11-10", "title": "New Research Lab Opens", "content": "The AI Department is proud to announce the opening of the new Computational Linguistics Lab."},
    {"id": 2, "date": "2025-11-05", "title": "Guest Speaker Announced", "content": "Dr. Lin will be speaking on Generative Models next Friday at 2 PM."},
]
# Use st.session_state to manage persistent feedback data
if 'feedback_list' not in st.session_state:
    st.session_state.feedback_list = []

# --- HELPER FUNCTIONS ---
def get_user_data(email):
    return USERS_DB.get(email)

def check_login(email, password):
    user = get_user_data(email)
    if user and user["password"] == password:
        return user
    return None

# --- STREAMLIT APP PAGES ---

def page_login_signup():
    st.title("🤖 AI Department Portal Access")
    tab_login, tab_signup = st.tabs(["🔒 Login", "✍️ Sign Up"])

    with tab_login:
        login_email = st.text_input("Email", key="login_email")
        login_password = st.text_input("Password", type="password", key="login_password")
        
        if st.button("Login", use_container_width=True):
            user_data = check_login(login_email, login_password)
            if user_data:
                st.session_state["logged_in"] = True
                st.session_state["user_role"] = user_data["role"]
                st.session_state["user_name"] = user_data["name"]
                st.session_state["user_email"] = login_email
                st.success(f"Welcome, {user_data['name']}!")
                st.session_state["page"] = "dashboard"
                st.rerun()
            else:
                st.error("Invalid email or password.")

    with tab_signup:
        st.subheader("Create a New Account")
        new_name = st.text_input("Your Full Name", key="new_name")
        new_email = st.text_input("Email (e.g., student@ai.edu)", key="new_email")
        new_password = st.text_input("Password", type="password", key="new_password")
        confirm_password = st.text_input("Confirm Password", type="password", key="confirm_password")
        new_role = "student" 

        if st.button("Sign Up", use_container_width=True):
            if new_password != confirm_password:
                st.error("Passwords do not match.")
            elif new_email in USERS_DB:
                st.error("This email is already registered.")
            elif not all([new_name, new_email, new_password]):
                 st.error("Please fill in all fields.")
            else:
                USERS_DB[new_email] = {"password": new_password, "role": new_role, "name": new_name}
                st.success(f"Account for **{new_name}** created successfully! Please login.")

def page_dashboard():
    st.title(f"🎉 Welcome, {st.session_state.get('user_name', 'User')}!")
    st.subheader("AI Department Student Dashboard")
    
    st.markdown("---")
    col1, col2 = st.columns([2, 1])

    with col1:
        st.header("Latest Department News")
        for item in NEWS_DATA:
            st.info(f"**{item['title']}** - {item['date']}\n\n{item['content']}")

    with col2:
        st.header("Featured Image")
        st.image("https://images.unsplash.com/photo-1542831371-29b0f74f9713?q=80&w=2070&auto=format&fit=crop", caption="Deep Learning Network Visualization", use_column_width=True)

    st.markdown("---")
    st.header("Available Courses")
    courses_df = pd.DataFrame(COURSES_DB).T
    st.dataframe(courses_df, use_container_width=True)

def page_feedback():
    st.title("💡 Feedback and Suggestions")
    st.write("We value your input. Please share your thoughts.")

    with st.form("feedback_form"):
        name = st.text_input("Your Name (Optional)", value=st.session_state.get('user_name', ''))
        email = st.text_input("Your Email (Optional)", value=st.session_state.get('user_email', ''))
        category = st.selectbox("Category", ["Course Content", "Instructor Feedback", "General Suggestion"])
        feedback_text = st.text_area("Your Feedback", height=200)
        
        submitted = st.form_submit_button("Submit Feedback")

        if submitted:
            feedback_entry = {
                "id": str(uuid.uuid4()),
                "name": name if name else "Anonymous",
                "email": email if email else "N/A",
                "category": category,
                "feedback": feedback_text,
                "status": "New"
            }
            st.session_state.feedback_list.append(feedback_entry)
            st.success("Thank you! Your feedback has been submitted.")

def page_admin_panel():
    st.title("⚙️ Admin Management Panel")
    
    if st.session_state.get("user_role") != "admin":
        st.error("🚫 Access Denied: You must be an Administrator to view this page.")
        return

    tab_courses, tab_feedback = st.tabs(["📚 Course Management", "💬 View Feedback"])

    with tab_courses:
        st.subheader("Dynamic Course Management")
        
        # Add Course
        with st.form("add_course_form", clear_on_submit=True):
            st.write("### Add New Course")
            course_code = st.text_input("Course Code (e.g., CS401)")
            course_title = st.text_input("Course Title")
            instructor = st.text_input("Instructor")
            credits = st.number_input("Credits", min_value=1, max_value=6, value=3)
            description = st.text_area("Description")
            
            if st.form_submit_button("Add Course"):
                if course_code in COURSES_DB:
                    st.error("Course code already exists.")
                elif not all([course_code, course_title, instructor, description]):
                    st.error("Please fill in all fields.")
                else:
                    COURSES_DB[course_code] = {
                        "title": course_title, "instructor": instructor, "credits": credits, "description": description
                    }
                    st.success(f"Course **{course_code}** added successfully!")
                    st.rerun()

        # View and Delete Courses
        st.write("### Current Courses")
        courses_df = pd.DataFrame(COURSES_DB).T
        st.dataframe(courses_df, use_container_width=True)
        
        course_to_delete = st.selectbox("Select Course to Delete", options=["--Select--"] + list(COURSES_DB.keys()))
        if course_to_delete != "--Select--" and st.button(f"Delete {course_to_delete}", type="primary"):
            del COURSES_DB[course_to_delete]
            st.warning(f"Course **{course_to_delete}** has been deleted.")
            st.rerun()


    with tab_feedback:
        st.subheader("Collected Feedback")
        if st.session_state.feedback_list:
            feedback_df = pd.DataFrame(st.session_state.feedback_list)
            st.dataframe(feedback_df, use_container_width=True)
        else:
            st.info("No feedback submissions yet.")

# --- MAIN APP LOGIC ---

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
    st.session_state["user_role"] = "guest"
    st.session_state["page"] = "login"
    
# Set Page Config (Important for deployment)
st.set_page_config(
    page_title="AI Department Portal",
    page_icon="🤖",
    layout="wide",
)

# Sidebar Navigation
with st.sidebar:
    st.title("Navigation")
    
    if st.session_state["logged_in"]:
        st.success(f"Logged in as: **{st.session_state['user_name']}**")
        
        # User-specific pages
        if st.button("📊 Dashboard"):
            st.session_state["page"] = "dashboard"
        if st.session_state["user_role"] == "admin":
            if st.button("⚙️ Admin Panel"):
                st.session_state["page"] = "admin"
                
        if st.button("💡 Give Feedback"):
            st.session_state["page"] = "feedback"

        st.markdown("---")
        if st.button("🚪 Logout", type="primary"):
            st.session_state["logged_in"] = False
            st.session_state["user_role"] = "guest"
            st.session_state["page"] = "login"
            st.rerun()
            
    else:
        st.info("Please login or signup to access the portal.")
        if st.button("🔒 Login / Sign Up"):
             st.session_state["page"] = "login"


# Main Content Router
if st.session_state["logged_in"]:
    if st.session_state["page"] == "dashboard":
        page_dashboard()
    elif st.session_state["page"] == "feedback":
        page_feedback()
    elif st.session_state["page"] == "admin":
        page_admin_panel()
    else:
        page_dashboard() 
else:
    page_login_signup()