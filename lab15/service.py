from datetime import date
from typing import Callable

from model import BookLoan


class LibraryService:

    def __init__(self, source, rule, tariff):
        self._source = source
        self._rule = rule
        self._tariff = tariff

    def execute(self, calculation_date: date):
        loans = self._source.load()

        overdue = self._rule(
            loans,
            calculation_date,
            self._tariff
        )

        total_fines = sum(
            fine for loan, days, fine in overdue
        )

        return {
            "overdue": overdue,
            "total_fines": total_fines,
            "count": len(overdue)
        }

    def group_by_reader(self, overdue):

        grouped = {}

        for loan, days, fine in overdue:

            reader_id = loan.reader_id

            if reader_id not in grouped:
                grouped[reader_id] = {
                    "reader_name": loan.reader_name,
                    "books": [],
                    "total_fine": 0
                }

            grouped[reader_id]["books"].append({
                "book_title": loan.book_title,
                "overdue_days": days,
                "fine": fine
            })

            grouped[reader_id]["total_fine"] += fine

        return grouped 
