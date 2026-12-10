from datetime import date
from pathlib import Path

from model import BookLoan
from rules import (
    calculate_imperative,
    calculate_functional,
    standard_tariff,
    preferential_tariff
)
from sources import MemorySource, CsvSource
from service import LibraryService


# Дата расчёта
CALCULATION_DATE = date(2026, 12, 10)


# Данные в памяти
memory_data = (
    BookLoan(
        1, 101, "Алия", "Война и мир",
        date(2026, 11, 1), date(2026, 11, 10)
    ),
    BookLoan(
        2, 102, "Данияр", "Преступление и наказание",
        date(2026, 11, 5), date(2026, 12, 1)
    ),
    BookLoan(
        3, 101, "Алия", "Мастер и Маргарита",
        date(2026, 11, 10), date(2026, 12, 5)
    ),
    BookLoan(
        4, 103, "Азамат", "Гарри Поттер",
        date(2026, 11, 15), date(2026, 12, 10)
    ),
    BookLoan(
        5, 104, "Мадина", "Алхимик",
        date(2026, 11, 20), date(2026, 12, 15)
    ),
    BookLoan(
        6, 105, "Аружан", "1984",
        date(2026, 11, 25), date(2026, 12, 20)
    )
)


# Загрузка CSV
csv_path = Path(__file__).parent / "data.csv"
csv_text = csv_path.read_text(encoding="utf-8")

memory_source = MemorySource(memory_data)
csv_source = CsvSource(csv_text)


def print_report(title, report, grouped):

    print("\n" + "=" * 55)
    print(title)
    print("=" * 55)

    print("\nСПИСОК ПРОСРОЧЕК:")

    for loan, days, fine in report["overdue"]:
        print(
            f"Читатель: {loan.reader_name} | "
            f"Книга: {loan.book_title} | "
            f"Просрочка: {days} дней | "
            f"Штраф: {fine} тенге"
        )

    print("\nГРУППИРОВКА ПО ЧИТАТЕЛЯМ:")

    for reader_id, information in grouped.items():
        print(
            f"{information['reader_name']} "
            f"(ID: {reader_id}) — "
            f"{information['total_fine']} тенге"
        )

    print("\nКоличество просрочек:", report["count"])
    print("Общая сумма штрафов:", report["total_fines"], "тенге")


def main():

    configurations = [
        ("Memory + Imperative", memory_source, calculate_imperative),
        ("Memory + Functional", memory_source, calculate_functional),
        ("CSV + Imperative", csv_source, calculate_imperative),
        ("CSV + Functional", csv_source, calculate_functional)
    ]

    results = []

    for title, source, rule in configurations:

        service = LibraryService(
            source,
            rule,
            standard_tariff
        )

        report = service.execute(CALCULATION_DATE)

        grouped = service.group_by_reader(
            report["overdue"]
        )

        print_report(title, report, grouped)

        results.append(report)

    # Проверка совпадения результатов
    first_result = results[0]["overdue"]

    for report in results[1:]:
        assert report["overdue"] == first_result

    print("\nПРОВЕРКА УСПЕШНА!")
    print("Все источники и реализации дают одинаковый результат.")


if __name__ == "__main__":
    main()
