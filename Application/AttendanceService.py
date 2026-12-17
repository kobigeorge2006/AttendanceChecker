from datetime import datetime
from secrets import token_urlsafe
from uuid import uuid4
from Domain.AttendanceRecord import AttendanceRecord
from Domain.AttendanceSession import AttendanceSession
from Domain.ClassRoster import ClassRoster
from Domain.Student import Student

class AttendanceService:
    def __init__(self, db):
        self.db = db

    def create_class(self, class_name):
        class_id = str(uuid4())
        class_roster = ClassRoster(class_id, class_name, [])

        self.db.save_class_roster(class_roster)

        return class_roster

    def enroll_student(self, class_id, student_id):
        class_roster = self.db.get_class_roster(class_id)
        student = self.db.get_student(student_id)

        if class_roster is None:
            raise ValueError(f"Class with ID {class_id} does not exist.")

        if student is None:
            raise ValueError(f"Student with ID {student_id} does not exist.")

        if student in class_roster.students:
            raise ValueError(f"Student with ID {student_id} is already enrolled in class {class_id}.")

        class_roster.add_student(student)
        self.db.save_class_roster(class_roster)
        return class_roster

    def start_session(self, class_id):
        roster = self.db.get_class_roster(class_id)
        if roster is None:
            raise ValueError(f"Class with ID {class_id} does not exist.")   

        session = AttendanceSession(
            str(uuid4()),
            class_id,
            session_token=token_urlsafe(32),
            is_open=True,
            start_time=datetime.now())

        self.db.save_attendance_session(session)

        return session

    def check_in(self, session_token, student_id, name):
        session = self.db.get_attendance_session_by_token(session_token)

        if session is None:
            raise ValueError("Invalid session token.")

        if not session.is_open:
            raise ValueError("This session is closed.")

        student = self.db.get_student(student_id)

        if student is None:
            raise ValueError(f"Student with ID {student_id} does not exist.")

        roster = self.db.get_class_roster(session.class_id)
        if roster is None:
            raise ValueError(f"Class with ID {session.class_id} does not exist.")

        is_enrolled = False

        for enrolled_student in roster.students:
            if enrolled_student.student_id == student_id:
                is_enrolled = True
                break

        if not is_enrolled:
            raise ValueError(f"Student with ID {student_id} is not enrolled in this class.")

        # Proceed with check-in logic
        if self.db.has_checked_in(session.session_id, student_id):
            raise ValueError(f"Student with ID {student_id} has already checked in for this session.")

        record = AttendanceRecord(
            str(uuid4()),
            student_id,
            session.session_id,
            datetime.now()
        )
        self.db.save_attendance_record(record)

    def add_student_to_class(self, class_id, student_name):
        student_id = str(uuid4())
        student = Student(student_id, student_name)
        self.db.save_student(student)
        return self.enroll_student(class_id, student_id)

    def create_student(self, student_id, name):
        student = Student(student_id, name)
        self.db.save_student(student)
        return student

    def close_session(self, session_id):
        session = self.db.get_attendance_session(session_id)
        if session is None:
            raise ValueError(f"Session with ID {session_id} does not exist.")
        session.is_open = False
        self.db.update_attendance_session(session)

        return session