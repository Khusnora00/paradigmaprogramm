from threading import Lock
from concurrent.futures import ThreadPoolExecutor


def register_students(students, main_places, reserve_places):
    """Регистрирует студентов на основные и резервные места."""

    if main_places < 0 or reserve_places < 0:
        raise ValueError("Количество мест не может быть отрицательным")

    lock = Lock()

    remaining_main = main_places
    remaining_reserve = reserve_places

    def register(student):

        nonlocal remaining_main, remaining_reserve

        with lock:

            if remaining_main > 0:
                remaining_main -= 1
                return student, "Основное место"

            elif remaining_reserve > 0:
                remaining_reserve -= 1
                return student, "Резерв"

            return student, "Отказ"

    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(register, students))

    accepted_main = sum(
        status == "Основное место" for _, status in results
    )

    accepted_reserve = sum(
        status == "Резерв" for _, status in results
    )

    rejected = sum(
        status == "Отказ" for _, status in results
    )

    assert remaining_main >= 0
    assert remaining_reserve >= 0
    assert accepted_main == main_places - remaining_main
    assert accepted_reserve == reserve_places - remaining_reserve

    print("\n===== РЕГИСТРАЦИЯ =====")
    print("Основные места:", accepted_main)
    print("Резервные места:", accepted_reserve)
    print("Отказано:", rejected)
    print("Осталось основных мест:", remaining_main)
    print("Осталось резервных мест:", remaining_reserve)

    return results 