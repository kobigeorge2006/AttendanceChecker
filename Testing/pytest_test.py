from Domain.ClassRoster import ClassRoster


def test_example():
    assert 1 + 1 == 2

def test_add_student():
    roster = ClassRoster("101", "Math", [])
    roster.add_student("Alice")
    assert "Alice" in roster.students