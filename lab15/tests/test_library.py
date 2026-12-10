import unittest
from datetime import date

from model import BookLoan
from rules import (
    calculate_imperative,
    calculate_functional,
    standard_tariff,
    preferential_tariff
)
from sources import MemorySource, CsvSource
from service import LibraryService


class LibraryTests(unittest.TestCase):

    def setUp(self):
        self.today = date(2026, 12, 10)

        self.loan = BookLoan(
            1, 101, "Алия", "Война и мир",
            date(2026, 11, 1),
            date(2026, 12, 1)
        )

        self.data = (self.loan,)

    # Тест 1. Обычный расчёт
    def test_normal_calculation(self):
        result = calculate_imperative(
            self.data, self.today
        )
        self.assertEqual(result[0][1], 9)
        self.assertEqual(result[0][2], 450)

    # Тест 2. Пустая коллекция
    def test_empty_data(self):
        result = calculate_imperative(
            (), self.today
        )
        self.assertEqual(result, [])

    # Тест 3. Книга возвращена вовремя
    def test_no_overdue(self):
        loan = BookLoan(
            2, 102, "Данияр", "Книга",
            date(2026, 12, 1),
            date(2026, 12, 10)
        )

        result = calculate_imperative(
            (loan,), self.today
        )

        self.assertEqual(result, [])

    # Тест 4. Стандартный тариф
    def test_standard_tariff(self):
        self.assertEqual(standard_tariff(5), 250)

    # Тест 5. Льготный тариф
    def test_preferential_tariff(self):
        self.assertEqual(preferential_tariff(5), 100)

    # Тест 6. Недопустимый тариф
    def test_invalid_tariff(self):
        with self.assertRaises(ValueError):
            standard_tariff(-5)

    # Тест 7. Повторяющийся ID
    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            MemorySource((self.loan, self.loan))

    # Тест 8. Совпадение двух реализаций
    def test_rules_equality(self):
        first = calculate_imperative(
            self.data, self.today
        )

        second = calculate_functional(
            self.data, self.today
        )

        self.assertEqual(first, second)

    # Тест 9. Неизменность входных данных
    def test_input_unchanged(self):
        original = self.data

        calculate_imperative(
            self.data, self.today
        )

        self.assertEqual(self.data, original)

    # Тест 10. Проверка CSV
    def test_csv_source(self):
        text = (
            "loan_id,reader_id,reader_name,book_title,"
            "issue_date,return_date\n"
            "1,101,Алия,Война и мир,"
            "2026-11-01,2026-12-01\n"
        )

        source = CsvSource(text)
        result = source.load()

        self.assertEqual(result, self.data)

    # Тест 11. Ошибка CSV
    def test_invalid_csv(self):
        source = CsvSource("wrong,data\n1,2\n")

        with self.assertRaises(ValueError):
            source.load()

    # Тест 12. Работа сервиса
    def test_service(self):
        source = MemorySource(self.data)

        service = LibraryService(
            source,
            calculate_imperative,
            standard_tariff
        )

        result = service.execute(self.today)

        self.assertEqual(result["total_fines"], 450)
        self.assertEqual(result["count"], 1)


if __name__ == "__main__":
    unittest.main()
