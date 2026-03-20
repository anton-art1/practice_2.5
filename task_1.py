import sqlite3


class Student:
    def __init__(self, first_name, last_name, middle_name, group_name, grades):
        self.first_name = first_name
        self.last_name = last_name
        self.middle_name = middle_name
        self.group_name = group_name
        self.grades = grades

    def to_tuple(self):
        return (
            self.first_name,
            self.last_name,
            self.middle_name,
            self.group_name,
            str(self.grades)
        )


class StudentDatabase:
    def __init__(self, db_name="resource/students.db"):
        self.db_name = db_name
        self.init_database()

    def init_database(self):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    middle_name TEXT NOT NULL,
                    group_name TEXT NOT NULL,
                    grades TEXT NOT NULL
                )
            ''')
            conn.commit()

    def add_student(self, student):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO students 
                    (first_name, last_name, middle_name, group_name, grades)
                    VALUES (?, ?, ?, ?, ?)
                ''', student.to_tuple())
                conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Ошибка при добавлении студента: {e}")
            return False

    def get_all_students(self):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM students')
                students = cursor.fetchall()
                return students
        except sqlite3.Error as e:
            print(f"Ошибка при получении списка студентов: {e}")
            return []

    def get_student(self, student_id):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM students WHERE id = ?', (student_id,))
                student = cursor.fetchone()
                return student
        except sqlite3.Error as e:
            print(f"Ошибка при получении студента: {e}")
            return None

    def update_student(self, student_id, student):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE students 
                    SET first_name = ?, last_name = ?, middle_name = ?, 
                        group_name = ?, grades = ?
                    WHERE id = ?
                ''', student.to_tuple() + (student_id,))
                conn.commit()

                if cursor.rowcount > 0:
                    print(f"Данные студента обновлены!")
                    return True
                else:
                    print(f"Студент с ID {student_id} не найден")
                    return False
        except sqlite3.Error as e:
            print(f"Ошибка при обновлении студента: {e}")
            return False

    def delete_student(self, student_id):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM students WHERE id = ?', (student_id,))
                conn.commit()

                if cursor.rowcount > 0:
                    print(f"Студент с ID {student_id} удален!")
                    return True
                else:
                    print(f"Студент с ID {student_id} не найден")
                    return False
        except sqlite3.Error as e:
            print(f"Ошибка при удалении студента: {e}")
            return False

    def get_students_by_group(self, group_name):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM students WHERE group_name = ?', (group_name,))
                students = cursor.fetchall()
                return students
        except sqlite3.Error as e:
            print(f"Ошибка при получении студентов группы: {e}")
            return []


def parse_grades(grades_input):
    try:
        grades = [int(g.strip()) for g in grades_input.split(',')]
        if len(grades) != 4:
            print("Должно быть ровно 4 оценки!")
            return []
        if not all(2 <= g <= 5 for g in grades):
            print("Оценки должны быть от 2 до 5!")
            return []
        return grades
    except ValueError:
        print("Оценки должны быть числами!")
        return []


def display_student(student):
    if not student:
        return

    student_id, first_name, last_name, middle_name, group_name, grades_str = student
    grades = eval(grades_str)
    average = sum(grades) / len(grades)

    print(f"\n{'-' * 50}")
    print(f"ID студента: {student_id}")
    print(f"ФИО: {last_name} {first_name} {middle_name}")
    print(f"Группа: {group_name}")
    print(f"Оценки: {', '.join(map(str, grades))}")
    print(f"Средний балл: {average:.2f}")
    print(f"{'-' * 50}")


def display_all_students(students):
    if not students:
        print("В базе данных нет студентов")
        return

    print("СПИСОК ВСЕХ СТУДЕНТОВ")

    for student in students:
        student_id, first_name, last_name, middle_name, group_name, grades_str = student
        grades = eval(grades_str)
        average = sum(grades) / len(grades)

        print(f"ID: {student_id} | {last_name} {first_name} {middle_name}")
        print(f"Группа: {group_name}")
        print(f"Оценки: {', '.join(map(str, grades))}")
        print(f"Средний балл: {average:.2f}")
        print('-' * 40)


def display_group_students(students, group_name):
    if not students:
        print(f"В группе {group_name} нет студентов")
        return

    print(f"СТУДЕНТЫ ГРУППЫ: {group_name}")

    for student in students:
        student_id, first_name, last_name, middle_name, _, grades_str = student
        grades = eval(grades_str)
        average = sum(grades) / len(grades)

        print(f"{last_name} {first_name} {middle_name}")
        print(f"ID: {student_id} | Оценки: {', '.join(map(str, grades))}")
        print(f"Средний балл: {average:.2f}")
        print('-' * 40)


def main():
    db = StudentDatabase()

    while True:
        print("СИСТЕМА УПРАВЛЕНИЯ ДАННЫМИ СТУДЕНТОВ")
        print("=" * 60)
        print("1. Добавить нового студента")
        print("2. Просмотреть всех студентов")
        print("3. Просмотреть информацию о студенте")
        print("4. Редактировать данные студента")
        print("5. Удалить студента")
        print("6. Просмотреть студентов группы со средними баллами")
        print("0. Выход")
        print("-" * 60)

        choice = input("Выберите действие (0-6): ").strip()

        if choice == '1':
            print("\n Добавление нового студента")
            first_name = input("Имя: ").strip()
            last_name = input("Фамилия: ").strip()
            middle_name = input("Отчество: ").strip()
            group_name = input("Группа: ").strip()

            while True:
                grades_input = input("Оценки (4 числа через запятую, от 2 до 5): ").strip()
                grades = parse_grades(grades_input)
                if grades:
                    break

            student = Student(first_name, last_name, middle_name, group_name, grades)
            db.add_student(student)

        elif choice == '2':
            print("\n Просмотр всех студентов")
            students = db.get_all_students()
            display_all_students(students)

        elif choice == '3':
            print("\n Просмотр информации о студенте")
            try:
                student_id = int(input("Введите ID студента: ").strip())
                student = db.get_student(student_id)

                if student:
                    display_student(student)
                else:
                    print(f"Студент с ID {student_id} не найден")
            except ValueError:
                print("ID должен быть числом!")

        elif choice == '4':
            print("\n Редактирование данных студента")
            try:
                student_id = int(input("Введите ID студента для редактирования: ").strip())
                student = db.get_student(student_id)

                if not student:
                    print(f"Студент с ID {student_id} не найден")
                    continue

                print("\n Текущие данные:")
                display_student(student)

                print("\nВведите новые данные (оставьте пустым, чтобы оставить без изменений):")
                first_name = input(f"Имя ({student[1]}): ").strip()
                last_name = input(f"Фамилия ({student[2]}): ").strip()
                middle_name = input(f"Отчество ({student[3]}): ").strip()
                group_name = input(f"Группа ({student[4]}): ").strip()

                first_name = first_name if first_name else student[1]
                last_name = last_name if last_name else student[2]
                middle_name = middle_name if middle_name else student[3]
                group_name = group_name if group_name else student[4]

                grades_input = input("Оценки (4 числа через запятую, Enter чтобы оставить текущие): ").strip()
                if grades_input:
                    grades = parse_grades(grades_input)
                    if not grades:
                        continue
                else:
                    grades = eval(student[5])

                updated_student = Student(first_name, last_name, middle_name, group_name, grades)
                db.update_student(student_id, updated_student)

            except ValueError:
                print("ID должен быть числом!")

        elif choice == '5':
            print("\n Удаление студента")
            try:
                student_id = int(input("Введите ID студента для удаления: ").strip())
                db.delete_student(student_id)

            except ValueError:
                print("ID должен быть числом!")

        elif choice == '6':
            print("\n Студенты группы со средними баллами")
            group_name = input("Введите название группы: ").strip()

            students = db.get_students_by_group(group_name)
            display_group_students(students, group_name)

        elif choice == '0':
            break

        else:
            print("\n✗ Неверный выбор. Пожалуйста, выберите действие от 0 до 6.")


if __name__ == "__main__":
    main()