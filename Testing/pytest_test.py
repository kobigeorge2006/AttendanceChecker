
from datetime import datetime
from Domain.AttendanceSession import AttendanceSession
from Domain.ClassRoster import ClassRoster
from Application.AttendanceService import AttendanceService
from Application.DataBase import Database
from Domain.Student import Student
from Domain.AttendanceRecord import AttendanceRecord
from Domain.AttendanceRecord import AttendanceRecord


def test_example():
    assert 1 + 1 == 2

def test_add_student():
    roster = ClassRoster("101", "Math", [])
    roster.add_student("Alice")
    assert "Alice" in roster.students

def test_create_class_roster():
    roster = ClassRoster("102", "Science", [])
    assert roster.class_id == "102"
    assert roster.class_name == "Science"
    assert roster.students == []

def test_remove_student():
    roster = ClassRoster("103", "History", [Student("s1", "Bob"), Student("s2", "Charlie")])
    result = roster.remove_student("s1")
    assert result is True
    assert Student("s1", "Bob") not in roster.students

def test_add_duplicate_student():
    roster = ClassRoster("104", "Art", [Student("s1", "David") ])
    assert roster.add_student(Student("s1", "David")) is False
    assert len(roster.students) == 1

    assert roster.add_student(Student("s2", "David")) is True
    assert len(roster.students) == 2

def test_start_attendance_session():
    db = Database(str(tmp_path / "attendance.db"))

    roster = ClassRoster("class1", "Math", [])
    db.save_class_roster(roster)

    attendance_service = AttendanceService(db)
    session = attendance_service.start_session("class1")

    assert session.is_open is True

def test_save_student():
    db = Database(str(tmp_path / "attendance.db"))
    student = Student("s1", "Eve")
    db.save_student(student)
    saved_student = db.get_student("s1")
    assert saved_student.student_id == "s1"
    assert saved_student.name == "Eve"
    assert saved_student is not None

def test_save_class_roster(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    roster = ClassRoster("class2", "Science", [])

    db.save_class_roster(roster)
    saved_roster = db.get_class_roster("class2")

    assert saved_roster is not None
    assert saved_roster.class_id == "class2"
    assert saved_roster.class_name == "Science"
    assert saved_roster is not None

def test_save_attendance_session(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    roster = ClassRoster("class3", "History", [])
    db.save_class_roster(roster)

    attendance_service = AttendanceService(db)
    session = attendance_service.start_session("class3")
    db.save_attendance_session(session)

    saved_session = db.get_attendance_session(session.session_id)
    assert saved_session is not None
    assert saved_session.session_id == session.session_id
    assert saved_session.session_id == session.session_id
    assert saved_session.class_id == "class3"
    assert saved_session.is_open is True

def test_record_attendance(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))

    record = AttendanceRecord("r1", "s1", "session1", datetime.now())
    db.save_attendance_record(record)
    saved_record = db.get_attendance_record("r1")
    
    assert saved_record is not None
    assert saved_record.record_id == "r1"
    assert saved_record.student_id == "s1"