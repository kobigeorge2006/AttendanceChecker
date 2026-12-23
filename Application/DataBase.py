from datetime import datetime
import sqlite3
from Domain.AttendanceRecord import AttendanceRecord
from Domain.AttendanceSession import AttendanceSession
from Domain.ClassRoster import ClassRoster
from Domain.Student import Student

class Database:
    def __init__(self,file_path:str = "attendance.db"):
        self.file_path = file_path
        self.create_tables()

    def create_tables(self):
        connection = sqlite3.connect(self.file_path)
        try:
            connection.execute('''
                CREATE TABLE IF NOT EXISTS students (
                    student_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL
                )
            ''')
            connection.execute('''
                CREATE TABLE IF NOT EXISTS class_rosters (
                    class_id TEXT PRIMARY KEY,
                    class_name TEXT NOT NULL
                )
            ''')
            connection.execute('''
                CREATE TABLE IF NOT EXISTS attendance_sessions (
                    session_id TEXT PRIMARY KEY,
                    class_id TEXT NOT NULL,
                    start_time TEXT NOT NULL,
                    is_open INTEGER NOT NULL,
                    session_token TEXT NOT NULL UNIQUE,
                    FOREIGN KEY (class_id) REFERENCES class_rosters (class_id)
                )
            ''')
            connection.execute('''
                CREATE TABLE IF NOT EXISTS attendance_records (
                    record_id TEXT PRIMARY KEY,
                    student_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    check_in_time TEXT NOT NULL,
                    UNIQUE (student_id, session_id),
                    FOREIGN KEY (student_id) REFERENCES students (student_id),
                    FOREIGN KEY (session_id) REFERENCES attendance_sessions (session_id)
                )
            ''')

            connection.execute('''
                CREATE TABLE IF NOT EXISTS enrollments (
                    class_id TEXT NOT NULL,
                    student_id TEXT NOT NULL,
                    PRIMARY KEY (class_id, student_id),
                    FOREIGN KEY (class_id) REFERENCES class_rosters (class_id),
                    FOREIGN KEY (student_id) REFERENCES students (student_id)
                )
            ''')
            connection.commit()
        finally:
            connection.close()

    def save_student(self, student):
        connection = sqlite3.connect(self.file_path)

        try:
            connection.execute(
                "INSERT INTO students (student_id, name) VALUES (?, ?)",
                (student.student_id, student.name)
            )
            connection.commit()
        finally:
            connection.close()


    def get_student(self, student_id):
        connection = sqlite3.connect(self.file_path)
        try:
            cursor = connection.execute(
                "SELECT student_id, name FROM students WHERE student_id = ?",
                (student_id,)
            )
            row = cursor.fetchone()
            if row:
                return Student(row[0], row[1])
            return None
        finally:
            connection.close()

    def save_class_roster(self, roster):
        connection = sqlite3.connect(self.file_path)
        try:
            with connection:
                connection.execute("""
                    INSERT OR REPLACE INTO class_rosters (class_id, class_name) 
                    VALUES (?, ?)
                    ON CONFLICT(class_id)
                    DO UPDATE SET class_name=excluded.class_name
                """, (roster.class_id, roster.class_name))
                connection.execute(
                    "DELETE FROM enrollments WHERE class_id = ?",
                    (roster.class_id,)
                )

                for student in roster.students:
                    connection.execute("""
                        INSERT OR REPLACE INTO students (student_id, name) 
                        VALUES (?, ?)
                        ON CONFLICT(student_id)
                        DO UPDATE SET name=excluded.name
                    """, (student.student_id, student.name))

                    connection.execute("""
                        INSERT OR REPLACE INTO enrollments (class_id, student_id)
                        VALUES (?, ?)
                    """, (roster.class_id, student.student_id))

        finally:
            connection.close()

    def get_students_in_class(self, class_id):
        connection = sqlite3.connect(self.file_path)
        try:
            cursor = connection.execute("""
                SELECT s.student_id, s.name
                FROM students AS s
                JOIN enrollments AS e
                ON e.student_id = s.student_id
                WHERE e.class_id = ?
            """, (class_id,))
            rows = cursor.fetchall()
            return [Student(row[0], row[1]) for row in rows]
        finally:
            connection.close()

    def get_class_roster(self, class_id):
        connection = sqlite3.connect(self.file_path)
        try:
            cursor = connection.execute(
                "SELECT class_id, class_name FROM class_rosters WHERE class_id = ?",
                (class_id,)
            )
            row = cursor.fetchone()
            if row:
                return ClassRoster(row[0], row[1], self.get_students_in_class(class_id))
            return None
        finally:
            connection.close()

    def get_all_classes(self):
        connection = sqlite3.connect(self.file_path)
        try:
            cursor = connection.execute(
                """
                SELECT class_id, class_name
                FROM class_rosters
                ORDER BY class_name
                """
            )
            return [
                {
                    "Class Name": row[1],
                    "Class ID": row[0]
                }
                for row in cursor.fetchall()
            ]
        finally:
            connection.close()

    def delete_class(self, class_id):
        connection = sqlite3.connect(self.file_path)
        try:
            with connection:
                connection.execute(
                    """
                    DELETE FROM attendance_records
                    WHERE session_id IN (
                        SELECT session_id
                        FROM attendance_sessions
                        WHERE class_id = ?
                    )
                    """,
                    (class_id,)
                )
                connection.execute(
                    "DELETE FROM attendance_sessions WHERE class_id = ?",
                    (class_id,)
                )
                connection.execute(
                    "DELETE FROM enrollments WHERE class_id = ?",
                    (class_id,)
                )
                cursor = connection.execute(
                    "DELETE FROM class_rosters WHERE class_id = ?",
                    (class_id,)
                )
                return cursor.rowcount > 0
        finally:
            connection.close()

    def save_attendance_session(self, session):
        connection = sqlite3.connect(self.file_path)
        try:
            connection.execute(
                "INSERT INTO attendance_sessions (session_id, class_id, start_time, is_open, session_token) VALUES (?, ?, ?, ?, ?)",
                (session.session_id, session.class_id, session.start_time.isoformat(), int(session.is_open), session.session_token)
            )
            connection.commit()
        finally:
            connection.close()

    def get_attendance_session_by_token(self, token):
        connection = sqlite3.connect(self.file_path)
        try:
            cursor = connection.execute(
                "SELECT session_id, class_id, start_time, is_open, session_token FROM attendance_sessions WHERE session_token = ?",
                (token,)
            )
            row = cursor.fetchone()
            if row:
                return AttendanceSession(row[0], row[1], datetime.fromisoformat(row[2]) if row[2] else None, bool(row[3]) if row[3] is not None else None, row[4])
            return None
        finally:
            connection.close()

    def update_attendance_session(self, session):
        connection = sqlite3.connect(self.file_path)
        try:
            connection.execute(
                "UPDATE attendance_sessions SET class_id = ?, start_time = ?, is_open = ?, session_token = ? WHERE session_id = ?",
                (session.class_id, session.start_time.isoformat(), int(session.is_open), session.session_token, session.session_id)
            )
            connection.commit()
        finally:
            connection.close()

    def has_checked_in(self, student_id, session_id):
        connection = sqlite3.connect(self.file_path)
        try:
            cursor = connection.execute(
                "SELECT * FROM attendance_records WHERE student_id = ? AND session_id = ?",
                (student_id, session_id)
            )
            row = cursor.fetchone()
            return row is not None
        finally:
            connection.close()

    def save_attendance_record(self, record):
        connection = sqlite3.connect(self.file_path)
        try:
            connection.execute(
                "INSERT INTO attendance_records (record_id, student_id, session_id, check_in_time) VALUES (?, ?, ?, ?)",
                (record.record_id, record.student_id, record.session_id, record.check_in_time.isoformat())
            )
            connection.commit()
        finally:
            connection.close()

    def get_attendance_records_by_session(self, session_id):
        connection = sqlite3.connect(self.file_path)
        try:
            cursor = connection.execute(
                "SELECT record_id, student_id, check_in_time FROM attendance_records WHERE session_id = ?",
                (session_id,)
            )
            records = []
            for row in cursor.fetchall():
                records.append(
                    AttendanceRecord(record_id=row[0], student_id=row[1], session_id=session_id, check_in_time=datetime.fromisoformat(row[2]) if row[2] else None)
                )
            return records
        finally:
            connection.close()

    def get_attendance_record(self, record_id):
        connection = sqlite3.connect(self.file_path)
        try:
            cursor = connection.execute(
                """
                SELECT record_id, student_id, session_id, check_in_time
                FROM attendance_records
                WHERE record_id = ?
                """,
                (record_id,)
            )
            row = cursor.fetchone()

            if row:
                return AttendanceRecord(
                    record_id=row[0],
                    student_id=row[1],
                    session_id=row[2],
                    check_in_time=datetime.fromisoformat(row[3])
                )

            return None
        finally:
            connection.close()

    def get_attendance_session(self, session_id: str):
        connection = sqlite3.connect(self.file_path)

        try:
            cursor = connection.execute("""
                SELECT session_id, class_id, start_time,
                       is_open, session_token
                FROM attendance_sessions
                WHERE session_id = ?
            """, (session_id,))

            row = cursor.fetchone()

            if row is None:
                return None

            return AttendanceSession(
                session_id=row[0],
                class_id=row[1],
                start_time=datetime.fromisoformat(row[2]),
                is_open=bool(row[3]),
                session_token=row[4]
            )
        finally:
            connection.close()

