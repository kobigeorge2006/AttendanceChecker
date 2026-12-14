import pytest
import sqlite3
from datetime import datetime
from Domain.AttendanceSession import AttendanceSession
from Domain.ClassRoster import ClassRoster
from Application.AttendanceService import AttendanceService
from Application.AttendanceAnalyzer import AttendanceAnalyzer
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

def test_start_attendance_session(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))

    roster = ClassRoster("class1", "Math", [])
    db.save_class_roster(roster)

    attendance_service = AttendanceService(db)
    session = attendance_service.start_session("class1")

    assert session.is_open is True

def test_save_student(tmp_path):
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


def test_same_name_different_ids_are_allowed():
    roster = ClassRoster(
        "104",
        "Art",
        [Student("d1", "David")]
    )

    assert roster.add_student(Student("d2", "David")) is True
    assert len(roster.students) == 2


def test_duplicate_id_is_rejected():
    roster = ClassRoster(
        "104",
        "Art",
        [Student("d1", "David")]
    )

    assert roster.add_student(Student("d1", "David")) is False
    assert len(roster.students) == 1


def test_save_and_load_class_roster(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    roster = ClassRoster(
        "class2",
        "Science",
        [Student("s1", "Alice")]
    )

    db.save_class_roster(roster)
    loaded = db.get_class_roster("class2")

    assert loaded is not None
    assert loaded.class_id == "class2"
    assert loaded.class_name == "Science"
    assert loaded.get_students()[0].student_id == "s1"

def test_remove_only_student_leaves_empty_roster():
    roster = ClassRoster("103", "History", [Student("s1", "Bob")])

    assert roster.remove_student("s1") is True
    assert roster.students == []


def test_remove_student_does_not_affect_other_names():
    roster = ClassRoster(
        "103",
        "History",
        [Student("s1", "Bob"), Student("s2", "Bob")]
    )

    assert roster.remove_student("s1") is True
    assert len(roster.students) == 1
    assert roster.students[0].student_id == "s2"


def test_get_students_returns_roster_list():
    students = [Student("s1", "Bob"), Student("s2", "Charlie")]
    roster = ClassRoster("103", "History", students)

    assert roster.get_students() == students


def test_duplicate_student_id_in_initial_roster_raises():
    with pytest.raises(ValueError):
        ClassRoster(
            "104",
            "Art",
            [Student("d1", "David"), Student("d1", "David")]
        )


def test_saved_roster_removes_deleted_enrollment(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    roster = ClassRoster(
        "class2",
        "Science",
        [Student("s1", "Alice"), Student("s2", "Bob")]
    )
    db.save_class_roster(roster)

    roster.remove_student("s1")
    db.save_class_roster(roster)
    loaded = db.get_class_roster("class2")

    assert [student.student_id for student in loaded.students] == ["s2"]


def test_get_unknown_class_returns_none(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))

    assert db.get_class_roster("missing") is None


def test_duplicate_attendance_record_is_rejected(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    record = AttendanceRecord(
        "r1", "s1", "session1", datetime.now()
    )

    db.save_attendance_record(record)

    with pytest.raises(sqlite3.IntegrityError):
        db.save_attendance_record(record)


def test_get_attendance_records_by_session(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    db.save_attendance_record(
        AttendanceRecord("r1", "s1", "session1", datetime.now())
    )
    db.save_attendance_record(
        AttendanceRecord("r2", "s2", "session1", datetime.now())
    )

    records = db.get_attendance_records_by_session("session1")

    assert len(records) == 2
    assert {record.student_id for record in records} == {"s1", "s2"}


def test_close_attendance_session(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    roster = ClassRoster("class1", "Math", [])
    db.save_class_roster(roster)

    session = AttendanceService(db).start_session("class1")
    closed_session = AttendanceService(db).close_session(session.session_id)

    assert closed_session.is_open is False


def test_get_attendance_record_unknown_id(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))

    assert db.get_attendance_record("missing") is None


def test_get_attendance_record_preserves_fields(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    check_in_time = datetime(2026, 1, 15, 9, 30)
    record = AttendanceRecord("r1", "s1", "session1", check_in_time)

    db.save_attendance_record(record)
    loaded = db.get_attendance_record("r1")

    assert loaded.record_id == "r1"
    assert loaded.student_id == "s1"
    assert loaded.session_id == "session1"
    assert loaded.check_in_time == check_in_time


def test_duplicate_attendance_record_id_is_rejected(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    db.save_attendance_record(
        AttendanceRecord("r1", "s1", "session1", datetime.now())
    )

    with pytest.raises(sqlite3.IntegrityError):
        db.save_attendance_record(
            AttendanceRecord("r1", "s2", "session2", datetime.now())
        )


def test_duplicate_check_in_for_student_and_session_is_rejected(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    db.save_attendance_record(
        AttendanceRecord("r1", "s1", "session1", datetime.now())
    )

    with pytest.raises(sqlite3.IntegrityError):
        db.save_attendance_record(
            AttendanceRecord("r2", "s1", "session1", datetime.now())
        )


def test_get_attendance_session_unknown_id(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))

    assert db.get_attendance_session("missing") is None


def test_get_attendance_session_preserves_fields(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    db.save_class_roster(ClassRoster("class1", "Math", []))
    session = AttendanceSession(
        "session1",
        "class1",
        datetime(2026, 1, 15, 9, 30),
        True,
        "session-token",
    )

    db.save_attendance_session(session)
    loaded = db.get_attendance_session("session1")

    assert loaded.session_id == "session1"
    assert loaded.class_id == "class1"
    assert loaded.start_time == datetime(2026, 1, 15, 9, 30)
    assert loaded.is_open is True
    assert loaded.session_token == "session-token"


def test_get_attendance_session_by_token_unknown_token(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))

    assert db.get_attendance_session_by_token("missing") is None


def test_get_attendance_session_by_token_returns_session(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    db.save_class_roster(ClassRoster("class1", "Math", []))
    session = AttendanceSession(
        "session1",
        "class1",
        datetime.now(),
        True,
        "session-token",
    )
    db.save_attendance_session(session)

    loaded = db.get_attendance_session_by_token("session-token")

    assert loaded.session_id == "session1"
    assert loaded.class_id == "class1"


def test_duplicate_session_tokens_are_rejected(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    db.save_class_roster(ClassRoster("class1", "Math", []))
    db.save_attendance_session(
        AttendanceSession(
            "session1",
            "class1",
            datetime.now(),
            True,
            "duplicate-token",
        )
    )

    with pytest.raises(sqlite3.IntegrityError):
        db.save_attendance_session(
            AttendanceSession(
                "session2",
                "class1",
                datetime.now(),
                True,
                "duplicate-token",
            )
        )


def test_update_attendance_session_persists_closed_state(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    db.save_class_roster(ClassRoster("class1", "Math", []))
    service = AttendanceService(db)
    session = service.start_session("class1")

    closed_session = service.close_session(session.session_id)
    loaded = db.get_attendance_session(session.session_id)

    assert closed_session.is_open is False
    assert loaded.is_open is False


def test_close_unknown_attendance_session_raises(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))

    with pytest.raises(ValueError, match="does not exist"):
        AttendanceService(db).close_session("missing")


def test_start_session_unknown_class_raises(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))

    with pytest.raises(ValueError, match="does not exist"):
        AttendanceService(db).start_session("missing")


def test_start_session_generates_unique_ids_and_tokens(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    db.save_class_roster(ClassRoster("class1", "Math", []))
    service = AttendanceService(db)

    first = service.start_session("class1")
    second = service.start_session("class1")

    assert first.session_id != second.session_id
    assert first.session_token != second.session_token
    assert db.get_attendance_session(first.session_id) is not None
    assert db.get_attendance_session(second.session_id) is not None


def test_attendance_analyzer_zero_percent(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    students = [Student("s1", "Alice"), Student("s2", "Bob")]
    db.save_class_roster(ClassRoster("class1", "Math", students))
    session = AttendanceService(db).start_session("class1")

    assert AttendanceAnalyzer(db).calculate_attendance(session.session_id) == 0.0


def test_attendance_analyzer_fifty_percent(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    students = [Student("s1", "Alice"), Student("s2", "Bob")]
    db.save_student(students[0])
    db.save_student(students[1])
    db.save_class_roster(ClassRoster("class1", "Math", students))
    service = AttendanceService(db)
    session = service.start_session("class1")
    service.check_in(session.session_token, "s1", "Alice")

    assert AttendanceAnalyzer(db).calculate_attendance(session.session_id) == 50.0


def test_attendance_analyzer_one_hundred_percent(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    students = [Student("s1", "Alice"), Student("s2", "Bob")]
    db.save_student(students[0])
    db.save_student(students[1])
    db.save_class_roster(ClassRoster("class1", "Math", students))
    service = AttendanceService(db)
    session = service.start_session("class1")
    service.check_in(session.session_token, "s1", "Alice")
    service.check_in(session.session_token, "s2", "Bob")

    assert AttendanceAnalyzer(db).calculate_attendance(session.session_id) == 100.0


def test_attendance_analyzer_empty_roster_zero_percent(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    db.save_class_roster(ClassRoster("class1", "Math", []))
    session = AttendanceService(db).start_session("class1")

    assert AttendanceAnalyzer(db).calculate_attendance(session.session_id) == 0.0


def test_attendance_analyzer_unknown_session_raises(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))

    with pytest.raises(ValueError, match="does not exist"):
        AttendanceAnalyzer(db).calculate_attendance("missing")


def test_attendance_analyzer_present_students(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    student = Student("s1", "Alice")
    db.save_student(student)
    db.save_class_roster(ClassRoster("class1", "Math", [student]))
    service = AttendanceService(db)
    session = service.start_session("class1")
    service.check_in(session.session_token, "s1", "Alice")

    present = AttendanceAnalyzer(db).get_present_students(session.session_id)

    assert [item.student_id for item in present] == ["s1"]


def test_attendance_analyzer_absent_students_when_none_checked_in(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    students = [Student("s1", "Alice"), Student("s2", "Bob")]
    db.save_class_roster(ClassRoster("class1", "Math", students))
    service = AttendanceService(db)
    session = service.start_session("class1")
    service.close_session(session.session_id)

    absent = AttendanceAnalyzer(db).get_absent_students(session.session_id)

    assert {student.student_id for student in absent} == {"s1", "s2"}


def test_attendance_analyzer_absent_students_empty_when_all_present(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    student = Student("s1", "Alice")
    db.save_student(student)
    db.save_class_roster(ClassRoster("class1", "Math", [student]))
    service = AttendanceService(db)
    session = service.start_session("class1")
    service.check_in(session.session_token, "s1", "Alice")
    service.close_session(session.session_id)

    assert AttendanceAnalyzer(db).get_absent_students(session.session_id) == []


def test_attendance_analyzer_open_session_rejects_absent_check(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))
    db.save_class_roster(ClassRoster("class1", "Math", []))
    session = AttendanceService(db).start_session("class1")

    with pytest.raises(ValueError, match="still open"):
        AttendanceAnalyzer(db).get_absent_students(session.session_id)


def test_attendance_analyzer_unknown_session_rejects_present_check(tmp_path):
    db = Database(str(tmp_path / "attendance.db"))

    with pytest.raises(ValueError, match="No attendance session"):
        AttendanceAnalyzer(db).get_present_students("missing")


def test_attendance_session_check_in_url_uses_token():
    session = AttendanceSession(
        "session1",
        "class1",
        datetime.now(),
        True,
        "secret-token",
    )

    assert session.get_check_in_url() == (
        "https://attendancechecker.com/checkin/secret-token"
    )

    