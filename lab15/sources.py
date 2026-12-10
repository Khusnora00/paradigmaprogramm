import csv
from io import StringIO
from datetime import date

from model import BookLoan


def validate_unique_ids(loans):
    ids = [loan.loan_id for loan in loans]

    if len(ids) != len(set(ids)):
        raise ValueError("Обнаружен повторяющийся ID выдачи")


class MemorySource:

    def __init__(self, loans):
        self._loans = tuple(loans)

        if not all(isinstance(loan, BookLoan) for loan in self._loans):
            raise ValueError("Неверный формат данных")

        validate_unique_ids(self._loans)

    def load(self):
        return self._loans


class CsvSource:

    def __init__(self, text):
        self._text = text

    def load(self):
        try:
            reader = csv.DictReader(StringIO(self._text))

            required_columns = {
                "loan_id",
                "reader_id",
                "reader_name",
                "book_title",
                "issue_date",
                "return_date"
            }

            if not required_columns.issubset(reader.fieldnames or []):
                raise ValueError("Отсутствуют необходимые столбцы CSV")

            loans = []

            for row in reader:
                loan = BookLoan(
                    loan_id=int(row["loan_id"]),
                    reader_id=int(row["reader_id"]),
                    reader_name=row["reader_name"],
                    book_title=row["book_title"],
                    issue_date=date.fromisoformat(row["issue_date"]),
                    return_date=date.fromisoformat(row["return_date"])
                )

                loans.append(loan)

            result = tuple(loans)
            validate_unique_ids(result)

            return result

        except (ValueError, TypeError, KeyError) as error:
            raise ValueError(f"Ошибка чтения CSV: {error}") from error 
