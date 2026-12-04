from dataclasses import dataclass
from typing import Callable
import csv
import io


# ==========================================
# 1. МОДЕЛЬ СТУДЕНТА
# ==========================================

@dataclass(frozen=True)
class Student:
    student_id: int
    name: str
    grades: tuple[int, ...]
    debts: int

    def __post_init__(self):

        if type(self.student_id) is not int:
            raise ValueError("ID должен быть целым числом")

        if self.student_id <= 0:
            raise ValueError("ID должен быть положительным")

        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Имя не задано")

        if not isinstance(self.grades, tuple):
            raise ValueError("Оценки должны быть tuple")

        for grade in self.grades:
            if type(grade) is not int:
                raise ValueError("Оценка должна быть целым числом")

            if grade < 0 or grade > 100:
                raise ValueError("Оценка должна быть от 0 до 100")

        if type(self.debts) is not int or self.debts < 0:
            raise ValueError("Неверное количество задолженностей")


# ==========================================
# 2. РАСЧЕТ СРЕДНЕГО БАЛЛА
# ==========================================

def mean_grade(student: Student) -> float | None:

    if not student.grades:
        return None

    return sum(student.grades) / len(student.grades)


# ==========================================
# 3. ПЕРВАЯ ПОЛИТИКА
# СТРОГИЕ УСЛОВИЯ
# ==========================================

def strict_policy(student: Student) -> str | None:

    average = mean_grade(student)

    if average is None:
        return "Отсутствуют оценки"

    if student.debts > 0:
        return "Есть академическая задолженность"

    if average < 85:
        return "Средний балл ниже 85"

    return None


# ==========================================
# 4. ВТОРАЯ ПОЛИТИКА
# ГИБКИЕ УСЛОВИЯ
# ==========================================

def flexible_policy(student: Student) -> str | None:

    average = mean_grade(student)

    if average is None:
        return "Отсутствуют оценки"

    if student.debts > 0:
        return "Есть академическая задолженность"

    if average < 75:
        return "Средний балл ниже 75"

    if min(student.grades) < 60:
        return "Есть оценка ниже 60"

    return None


Policy = Callable[[Student], str | None]


# ==========================================
# 5. ФОРМИРОВАНИЕ РЕЙТИНГА
# ==========================================

def build_rating(students, policy: Policy):

    seen_ids = set()
    admitted = []
    rejected = []

    for student in students:

        if not isinstance(student, Student):
            raise ValueError("Некорректный объект студента")

        if student.student_id in seen_ids:
            raise ValueError("Обнаружен повторяющийся ID")

        seen_ids.add(student.student_id)

        average = mean_grade(student)
        reason = policy(student)

        if reason is None:

            admitted.append((
                student.student_id,
                student.name,
                average
            ))

        else:

            rejected.append((
                student.student_id,
                student.name,
                reason
            ))

    admitted.sort(key=lambda x: (-x[2], x[0]))

    return admitted, rejected


# ==========================================
# 6. РАЗБОР CSV
# ==========================================

def parse_students(text: str) -> tuple[Student, ...]:

    if not isinstance(text, str):
        raise ValueError("Входные данные должны быть текстом")

    reader = csv.DictReader(io.StringIO(text))

    expected = [
        "student_id",
        "name",
        "grades",
        "debts"
    ]

    if reader.fieldnames != expected:
        raise ValueError("Неверный заголовок CSV")

    students = []

    for line_number, row in enumerate(reader, start=2):

        try:

            if None in row:
                raise ValueError("Лишние поля в CSV")

            if any(value is None for value in row.values()):
                raise ValueError("Пропущено поле CSV")

            raw_grades = row["grades"].strip()

            if raw_grades:
                grades = tuple(
                    int(g.strip())
                    for g in raw_grades.split(";")
                )
            else:
                grades = ()

            student = Student(
                student_id=int(row["student_id"]),
                name=row["name"].strip(),
                grades=grades,
                debts=int(row["debts"])
            )

            students.append(student)

        except (ValueError, TypeError) as error:

            raise ValueError(
                f"Ошибка в строке {line_number}: {error}"
            ) from error

    return tuple(students)


# ==========================================
# 7. ПРОВЕРКА ОШИБОК
# ==========================================

def expect_error(action, description):

    try:
        action()

    except (ValueError, TypeError):
        return

    raise AssertionError(
        f"Тест не пройден: {description}"
    )


# ==========================================
# 8. ТЕСТИРОВАНИЕ
# ==========================================

def run_tests():

    a = Student(101, "Алия", (90, 95), 0)
    b = Student(102, "Дамир", (80, 85), 0)
    c = Student(103, "Мадина", (90, 90), 1)
    d = Student(104, "Арман", (), 0)
    e = Student(105, "Диана", (70, 80), 0)

    students = (a, b, c, d, e)

    # Тест 1. Строгая политика

    result, rejected = build_rating(
        students, strict_policy
    )

    if result != [(101, "Алия", 92.5)]:
        raise AssertionError("Ошибка строгой политики")

    # Тест 2. Гибкая политика

    result, rejected = build_rating(
        students, flexible_policy
    )

    expected = [
        (101, "Алия", 92.5),
        (102, "Дамир", 82.5),
        (105, "Диана", 75.0)
    ]

    if result != expected:
        raise AssertionError("Ошибка гибкой политики")

    # Тест 3. Студент без оценок

    if mean_grade(d) is not None:
        raise AssertionError("Ошибка пустых оценок")

    # Тест 4. Пустая коллекция

    if build_rating((), strict_policy) != ([], []):
        raise AssertionError("Ошибка пустой коллекции")

    # Тест 5. Оценка выше 100

    expect_error(
        lambda: Student(1, "Алия", (101,), 0),
        "Проверка максимальной оценки"
    )

    # Тест 6. Неправильный ID

    expect_error(
        lambda: Student(0, "Алия", (80,), 0),
        "Проверка ID"
    )

    # Тест 7. Отрицательные задолженности

    expect_error(
        lambda: Student(1, "Алия", (80,), -1),
        "Проверка задолженностей"
    )

    # Тест 8. Повторяющиеся ID

    expect_error(
        lambda: build_rating((a, a), strict_policy),
        "Проверка повторяющихся ID"
    )

    # Тест 9. Пустое имя

    expect_error(
        lambda: Student(1, "", (80,), 0),
        "Проверка имени"
    )

    # Тест 10. Неправильный CSV

    expect_error(
        lambda: parse_students("id,name,grades"),
        "Проверка заголовка CSV"
    )

    # Тест 11. Пропущенное поле

    expect_error(
        lambda: parse_students(
            "student_id,name,grades,debts\n1,Алия,80"
        ),
        "Проверка пропущенного поля"
    )

    # Тест 12. Проверка неизменности данных

    original = students

    build_rating(students, strict_policy)

    if students != original:
        raise AssertionError("Исходные данные изменились")

    # Тест 13. Повторный вызов

    first = build_rating(students, strict_policy)
    second = build_rating(students, strict_policy)

    if first != second:
        raise AssertionError("Результаты различаются")

    # Тест 14. Замена политики

    strict_result = build_rating((e,), strict_policy)
    flexible_result = build_rating((e,), flexible_policy)

    if len(strict_result[0]) != 0:
        raise AssertionError("Ошибка строгой политики")

    if len(flexible_result[0]) != 1:
        raise AssertionError("Ошибка гибкой политики")

    # Тест 15. Оценки 0 и 100

    f = Student(106, "Саша", (0, 100), 0)

    if mean_grade(f) != 50.0:
        raise AssertionError("Ошибка расчета среднего")

    # Тест 16. Сортировка по ID

    x = Student(202, "Оля", (90,), 0)
    y = Student(201, "Ира", (90,), 0)

    rating, _ = build_rating(
        (x, y), strict_policy
    )

    expected_order = [
        (201, "Ира", 90.0),
        (202, "Оля", 90.0)
    ]

    if rating != expected_order:
        raise AssertionError("Ошибка сортировки")

    # Тест 17. Проверка неверной оценки в CSV

    expect_error(
        lambda: parse_students(
            "student_id,name,grades,debts\n"
            "1,Алия,abc,0\n"
        ),
        "Проверка неверной оценки CSV"
    )


# ==========================================
# 9. ГЛАВНАЯ ФУНКЦИЯ
# ==========================================

def main():

    try:

        run_tests()

        csv_text = (
            "student_id,name,grades,debts\n"
            "101,Алия,90;95,0\n"
            "102,Дамир,80;85,0\n"
            "103,Мадина,90;90,1\n"
            "104,Арман,,0\n"
            "105,Диана,70;80,0\n"
        )

        students = parse_students(csv_text)

        print("ВСЕ 17 ТЕСТОВ УСПЕШНО ПРОЙДЕНЫ!")

        print("\n========== СТРОГАЯ ПОЛИТИКА ==========")

        admitted, rejected = build_rating(
            students, strict_policy
        )

        print("\nДопущенные студенты:")

        for student_id, name, average in admitted:
            print(f"{student_id} {name}: {average:.2f}")

        print("\nОтказано:")

        for student_id, name, reason in rejected:
            print(f"{student_id} {name}: {reason}")

        print("\n========== ГИБКАЯ ПОЛИТИКА ==========")

        admitted, rejected = build_rating(
            students, flexible_policy
        )

        print("\nДопущенные студенты:")

        for student_id, name, average in admitted:
            print(f"{student_id} {name}: {average:.2f}")

        print("\nОтказано:")

        for student_id, name, reason in rejected:
            print(f"{student_id} {name}: {reason}")

    except (ValueError, AssertionError) as error:

        print("ОШИБКА:", error)


if __name__ == "__main__":
    main()

try:
    test_student = Student(1, "Алия", (101,), 0)
    print("ОШИБКА: оценка 101 принята")

except ValueError as error:
    print("ПРОВЕРКА ПРОЙДЕНА:", error)