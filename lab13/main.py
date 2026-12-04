from concurrent.futures import (
    ThreadPoolExecutor,
    ProcessPoolExecutor
)

from data_generator import generate_students

from workers import (
    summarize_block,
    summarize_with_wait,
    combine_results,
    make_blocks,
    check_student
)

from statistics import measure

from registration import register_students


def main():

    print("ЛАБОРАТОРНАЯ РАБОТА №13")
    print("Вариант 18 — Спортивные секции")

    for size in (400, 4000):

        print("\n==============================")
        print("Количество студентов:", size)

        students = generate_students(size, seed=18)

        blocks = make_blocks(students, 100)

        expected = combine_results(
            list(map(summarize_block, blocks))
        )

        print("Количество блоков:", len(blocks))

        for workers in (1, 2, 4):

            print("\nКоличество работников:", workers)

            # Последовательная обработка
            result, times, med = measure(
                blocks, summarize_block
            )

            assert result == expected

            print("\nПоследовательно:")
            print("Времена:", times)
            print("Медиана:", round(med, 5))

            # Потоки с имитацией ожидания
            thread_result, thread_times, thread_med = measure(
                blocks,
                summarize_with_wait,
                ThreadPoolExecutor,
                workers
            )

            sequential_io, _, _ = measure(
                blocks, summarize_with_wait
            )

            assert thread_result == sequential_io

            print("\nПотоки:")
            print("Времена:", thread_times)
            print("Медиана:", round(thread_med, 5))

            # Процессы без задержки
            process_result, process_times, process_med = measure(
                blocks,
                summarize_block,
                ProcessPoolExecutor,
                workers
            )

            assert process_result == expected

            print("\nПроцессы:")
            print("Времена:", process_times)
            print("Медиана:", round(process_med, 5))

    # Личные результаты
    print("\n===== ЛИЧНЫЕ ИТОГИ =====")

    for student in students[:10]:

        status = (
            "Допущен"
            if check_student(student)
            else "Не допущен"
        )

        print(student["name"], status)

    # Регистрация
    applications = [
        f"Student_{i}" for i in range(1, 21)
    ]

    register_students(
        applications,
        main_places=5,
        reserve_places=3
    )


if __name__ == "__main__":
    main()