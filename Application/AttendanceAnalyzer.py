class AttendanceAnalyzer:
    def __init__(self, db):
        self.db = db

    def get_present_students(self, session_id):
        session = self.db.get_attendance_session(session_id)
        if session is None:
            raise ValueError(f"No attendance session found for session ID {session_id}.")

        records = self.db.get_attendance_records_by_session(session_id)
        present_students = []

        for record in records:
            student = self.db.get_student(record.student_id)

            if student is not None:
                present_students.append(student)

        return present_students

    def get_absent_students(self, session_id):
        session = self.db.get_attendance_session(session_id)

        if session is None:
            raise ValueError(f"No attendance session found for session ID {session_id}.")

        if session.is_open:
            raise ValueError(f"Attendance session with ID {session_id} is still open. Please close the session before checking for absent students.")

        roster = self.db.get_class_roster(session.class_id)

        if roster is None:
            raise ValueError(f"Class roster with ID {session.class_id} does not exist.")

        records = self.db.get_attendance_records_by_session(session_id)

        present_ids = set()

        for record in records:
            present_ids.add(record.student_id)

        absent_students = []
        for student in roster.students:
            if student.student_id not in present_ids:
                absent_students.append(student)

        return absent_students

    def calculate_attendance(self, session_id):
        session = self.db.get_attendance_session(session_id)
        if session is None:
            raise ValueError(f"Attendance session with ID {session_id} does not exist.")

        roster = self.db.get_class_roster(session.class_id)
        if roster is None:
            raise ValueError(f"Class roster with ID {session.class_id} does not exist.")

        total_students = len(roster.students)
        if total_students == 0:
            return 0.0

        present_students = self.get_present_students(session_id)
        attendance_percentage = (len(present_students) / total_students) * 100
        return attendance_percentage

    def get_attendance_summary(self, class_id, start_date, end_date):
        pass