def check_student(student):
    """
    Проверяет выполнение всех спортивных нормативов.
    Возвращает True, если студент выполнил все нормативы.
    """

    results = student["results"]
    norms = student["norms"]

    for norm in norms:

        if results[norm] < norms[norm]:
            return False

    return True


def summarize_block(block):
    """
    Обрабатывает один блок студентов.
    Возвращает частичную статистику.
    """

    count = 0
    admitted = 0
    not_admitted = 0

    faculties = {}

    for student in block:

        count += 1

        result = check_student(student)

        if result:
            admitted += 1
        else:
            not_admitted += 1

        faculty = student["faculty"]

        if faculty not in faculties:
            faculties[faculty] = {
                "total": 0,
                "admitted": 0
            }

        faculties[faculty]["total"] += 1

        if result:
            faculties[faculty]["admitted"] += 1

    return {
        "count": count,
        "admitted": admitted,
        "not_admitted": not_admitted,
        "faculties": faculties
    }


def combine_results(parts):
    """
    Объединяет частичные результаты всех работников.
    """

    total_count = 0
    total_admitted = 0
    total_not_admitted = 0

    faculties = {}

    for part in parts:

        total_count += part["count"]
        total_admitted += part["admitted"]
        total_not_admitted += part["not_admitted"]

        for faculty, values in part["faculties"].items():

            if faculty not in faculties:
                faculties[faculty] = {
                    "total": 0,
                    "admitted": 0
                }

            faculties[faculty]["total"] += values["total"]
            faculties[faculty]["admitted"] += values["admitted"]

    admission_rate = (
        total_admitted / total_count * 100
        if total_count > 0 else 0
    )

    return {
        "count": total_count,
        "admitted": total_admitted,
        "not_admitted": total_not_admitted,
        "admission_rate": admission_rate,
        "faculties": faculties
    }


def make_blocks(data, block_size):
    """
    Разделяет список студентов на независимые блоки.
    """

    if not isinstance(block_size, int) or isinstance(block_size, bool) or block_size <= 0:
        raise ValueError("Размер блока должен быть положительным")

    blocks = []

    for i in range(0, len(data), block_size):
        blocks.append(data[i:i + block_size])

    return blocks 
from time import sleep


def summarize_with_wait(block):
    """Имитирует ожидание ввода-вывода."""
    sleep(0.05)
    return summarize_block(block)