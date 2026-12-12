from Domain.Student import Student


class ClassRoster:
    def __init__(self, class_id: int, class_name: str, students: list[Student]):
        self.class_id : int = class_id
        self.class_name : str= class_name
        self.students : list[Student] = students
        student_ids = [student.student_id for student in self.students]
        if len(student_ids) != len(set(student_ids)):
            raise ValueError("A student ID can only appear once in a class roster")

    def add_student(self, student: Student):
        if any(existing.student_id == student.student_id for existing in self.students):
            return False
        self.students.append(student)
        return True

    def remove_student(self, student_id: str):
        for student in self.students:
            if student.student_id == student_id:
                self.students.remove(student)
                return True
        return False

    def get_students(self):
        return self.students
