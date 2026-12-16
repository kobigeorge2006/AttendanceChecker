import streamlit as st

def show_welcome_screen():
    st.title("Welcome to the Attendance Checker App")
    st.write("This application allows teachers to manage attendance efficiently.")
    st.write("Use the navigation menu on the left to access different features.")

def show_teacher_dashboard():
    pass

def show_roster_form():
    pass

def display_qr_code():
    pass

def show_check_in_form():
    pass

def display_attendance():
    pass

def show_assistance_chat():
    pass

st.set_page_config(
    page_title="Attendance Checker",
    layout="wide"
)


st.sidebar.title("Attendance Checker")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Class Roster",
        "Take Attendance",
        "Attendance Records",
        "AI Assistant"
    ],
    index = None
)
if page is None:
    show_welcome_screen()
if page == "Dashboard":
    show_teacher_dashboard()

elif page == "Class Roster":
    show_roster_form()

elif page == "Take Attendance":
    display_qr_code()

elif page == "Attendance Records":
    display_attendance()

elif page == "AI Assistant":
    show_assistance_chat()