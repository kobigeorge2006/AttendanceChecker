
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