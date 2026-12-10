from datetime import date
from typing import Callable

from model import BookLoan


# Стандартный тариф: 50 тенге за день
def standard_tariff(days: int) -> int:
    if type(days) is not int or days < 0:
        raise ValueError("Количество дней не может быть отрицательным")

    return days * 50


# Льготный тариф: 20 тенге за день
def preferential_tariff(days: int) -> int:
    if type(days) is not int or days < 0:
        raise ValueError("Количество дней не может быть отрицательным")

    return days * 20


def validate_tariff(tariff: Callable[[int], int]) -> None:
    if not callable(tariff):
        raise ValueError("Тариф должен быть функцией")


# Императивная реализация
def calculate_imperative(
    loans: tuple[BookLoan, ...],
    calculation_date: date,
    tariff: Callable[[int], int] = standard_tariff
) -> list[tuple[BookLoan, int, int]]:

    if not isinstance(calculation_date, date):
        raise ValueError("Неверная дата расчёта")

    validate_tariff(tariff)

    result = []

    for loan in loans:
        overdue_days = (
            calculation_date - loan.return_date
        ).days

        if overdue_days > 0:
            fine = tariff(overdue_days)

            result.append(
                (loan, overdue_days, fine)
            )

    return sorted(
        result,
        key=lambda item: (item[0].reader_id, item[0].loan_id)
    )


# Функциональная реализация
def calculate_functional(
    loans: tuple[BookLoan, ...],
    calculation_date: date,
    tariff: Callable[[int], int] = standard_tariff
) -> list[tuple[BookLoan, int, int]]:

    if not isinstance(calculation_date, date):
        raise ValueError("Неверная дата расчёта")

    validate_tariff(tariff)

    result = (
        (
            loan,
            (calculation_date - loan.return_date).days,
            tariff((calculation_date - loan.return_date).days)
        )
        for loan in loans
        if (calculation_date - loan.return_date).days > 0
    )

    return sorted(
        result,
        key=lambda item: (item[0].reader_id, item[0].loan_id)
    )
