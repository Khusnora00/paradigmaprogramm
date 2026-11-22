import asyncio
import time
from typing import Any

SENTINEL = object()

# Входные данные
records: list[dict[str, Any]] = [
    {
        "student": "Алия",
        "file": "homework_aliya.pdf",
        "size": 8,
        "delay": 0.2
    },
    {
        "student": "Дамир",
        "file": "homework_damir.docx",
        "size": 7,
        "delay": 0.2
    },
    {
        "student": "Руслан",
        "file": "homework_ruslan.zip",
        "size": 9,
        "delay": 0.2
    },
    {
        "student": "",
        "file": "homework_unknown.pdf",
        "size": 2,
        "delay": 0.2
    },
    {
        "student": "Мадина",
        "file": "",
        "size": 3,
        "delay": 0.2
    },
    {
        "student": "Аружан",
        "file": "homework_aruzhan.pdf",
        "size": 1,
        "delay": 0.8
    }
]


# Проверка входных данных
def validate_record(record: dict[str, Any]) -> None:

    student = str(record.get("student", "")).strip()
    filename = str(record.get("file", "")).strip()
    size = record.get("size")

    if not student:
        raise ValueError("Не указано имя студента")

    if not filename:
        raise ValueError("Не указано имя файла")

    if (
        not isinstance(size, (int, float))
        or isinstance(size, bool)
        or size <= 0
    ):
        raise ValueError(
            "Размер файла должен быть положительным числом"
        )


# Асинхронная обработка файла
async def process_file(
    record: dict[str, Any],
    size_state: dict[str, float],
    size_lock: asyncio.Lock,
    total_size_limit: float
) -> dict[str, Any]:

    delay = float(record.get("delay", 0.2))

    async with asyncio.timeout(0.5):

        await asyncio.sleep(delay)

        validate_record(record)

        size = float(record["size"])

        async with size_lock:

            new_total = size_state["accepted_size"] + size

            if new_total > total_size_limit:
                raise ValueError(
                    f"Превышен общий лимит: "
                    f"{new_total:g} МБ > "
                    f"{total_size_limit:g} МБ"
                )

            size_state["accepted_size"] = new_total

        return {
            "student": record["student"].strip(),
            "file": record["file"].strip(),
            "size": size,
            "status": "проверен"
        }


# Производитель
async def producer(
    queue: asyncio.Queue,
    data: list[dict[str, Any]],
    consumer_count: int
) -> None:

    for record in data:

        await asyncio.sleep(0.1)

        await queue.put(record)

        print("Получен файл:", record)

    # Отправляем сигнал каждому потребителю
    for _ in range(consumer_count):
        await queue.put(SENTINEL)


# Потребитель
async def consumer(
    name: str,
    queue: asyncio.Queue,
    results: list[dict[str, Any]],
    errors: list[str],
    size_state: dict[str, float],
    size_lock: asyncio.Lock,
    total_size_limit: float,
    counters: dict[str, int]
) -> None:

    while True:

        item = await queue.get()

        try:

            if item is SENTINEL:
                print(name, "завершил работу")
                return

            counters["processed"] += 1

            try:

                result = await process_file(
                    item,
                    size_state,
                    size_lock,
                    total_size_limit
                )

                results.append(result)

                print(name, "проверил:", result)

            except TimeoutError:

                errors.append(
                    f"{item.get('file', '<без имени>')}: "
                    "превышено время проверки"
                )

                counters["rejected"] += 1

            except ValueError as error:

                errors.append(f"{item}: {error}")

                counters["rejected"] += 1

        finally:

            queue.task_done()


# Главная корутина
async def main() -> None:

    queue = asyncio.Queue(maxsize=3)

    results: list[dict[str, Any]] = []
    errors: list[str] = []

    size_state = {"accepted_size": 0.0}
    size_lock = asyncio.Lock()

    counters = {
        "processed": 0,
        "rejected": 0
    }

    total_size_limit = 20.0
    consumer_count = 2

    started = time.perf_counter()

    # Создание двух потребителей
    workers = [
        asyncio.create_task(
            consumer(
                f"worker-{number}",
                queue,
                results,
                errors,
                size_state,
                size_lock,
                total_size_limit,
                counters
            )
        )
        for number in range(1, consumer_count + 1)
    ]

    # Запуск производителя
    await producer(queue, records, consumer_count)

    # Ожидание обработки всех элементов
    await queue.join()

    # Ожидание завершения потребителей
    await asyncio.gather(*workers)

    elapsed = time.perf_counter() - started

    # Итоговая статистика
    print("\n========== ИТОГОВАЯ СТАТИСТИКА ==========")

    print(f"Получено файлов: {len(records)}")
    print(f"Обработано файлов: {counters['processed']}")
    print(f"Успешно проверено: {len(results)}")
    print(f"Отклонено: {counters['rejected']}")

    print(
        f"Общий размер принятых файлов: "
        f"{size_state['accepted_size']:.2f} МБ"
    )

    print(f"Ограничение общего размера: {total_size_limit:.2f} МБ")
    print(f"Время выполнения: {elapsed:.2f} с")

    if errors:

        print("\nСообщения об ошибках:")

        for error in errors:
            print("-", error)


if __name__ == "__main__":
    asyncio.run(main())