import streamlit as st
from Application.AttendanceService import AttendanceService
from Application.DataBase import Database
from Application.QrCodeGenerator import QrCodeGenerator 
from urllib.parse import urlencode


def show_welcome_screen():
    st.title("Welcome to the Attendance Checker App")
    st.write("This application allows teachers to manage attendance efficiently.")
    st.write("Use the navigation menu on the left to access different features.")

def show_teacher_dashboard():
    st.title("Teacher Dashboard")

    st.subheader("All classes")

    classes = Database().get_all_classes()

    if classes:
        st.dataframe(classes, hide_index=True, use_container_width=True)
    else: 
        st.info("No classes found. Please create a class first.")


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
    st.title("Take Attendance")

    class_id = st.text_input("Class ID")

    if st.button("Generate QR Code"):
        if class_id.strip():
            base_url = "http://localhost:8501"
            check_in_url = f"{base_url}?{urlencode({'page': 'check-in', 'class_id': class_id})}"

            qr_code_generator = QrCodeGenerator()
            qr_code_image = qr_code_generator.generate_qr_code(check_in_url)

            st.image(qr_code_image, caption="Scan this QR code to check in")
        else:
            st.error("Please enter a class ID")

def show_check_in_form():
    st.title("Student Check-In")

    class_id = st.query_params.get("class_id", "")
    student_name = st.text_input("Student Name")

    if st.button("Check In"):
        if student_name.strip() and class_id:
            st.success(
                f"{student_name} checked in to class {class_id}"
            )
        else:
            st.error("Missing student name or class ID")

def display_attendance():
    pass

def show_assistance_chat():
    pass

st.set_page_config(
    page_title="Attendance Checker",
    layout="wide"
)

if st.query_params.get("page") == "check-in":
    show_check_in_form()
    st.stop()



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