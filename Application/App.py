import streamlit as st
from Application.AttendanceService import AttendanceService
from Application.DataBase import Database

def show_welcome_screen():
    st.title("Welcome to the Attendance Checker App")
    st.write("This application allows teachers to manage attendance efficiently.")
    st.write("Use the navigation menu on the left to access different features.")

def show_teacher_dashboard():
    pass

def show_roster_form():
    st.title("Class Roster")

    st.subheader("Create a class")

    class_name = st.text_input("Class Name")

    if st.button("Create Class"):
        if class_name.strip():
            attendance_service = AttendanceService(Database())
            roster = attendance_service.create_class(class_name)
            st.success(
                f"Class created successfully! Class ID: {roster.class_id}"
            )
        else:
            st.error("Please enter a class name")

    student_name = st.text_input("Student Name")
    class_id = st.text_input("Class ID")

    if st.button("Add student"):
        if student_name.strip() and class_id.strip():
            attendance_service = AttendanceService(Database())
            roster = attendance_service.add_student_to_class(
                class_id,
                student_name
            )
            st.success("Student added successfully!")
        else:
            st.error("Please enter the class ID and student name")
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