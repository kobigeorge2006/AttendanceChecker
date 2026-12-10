class ClassRoster:
    def __init__(self, class_id: int,class_name: str,students: list):
        self.class_id : int = class_id
        self.class_name : str= class_name
        self.students : list = students

    def add_student(self,student):
        self.students.append(student)

    def remove_student(self, student_id):
        for student in self.students:
            if student.student_id == student_id:
                self.students.remove(student)
                return True
        return False

    def get_students(self):
        return self.students
