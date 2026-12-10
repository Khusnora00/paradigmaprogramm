from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class BookLoan:
    loan_id: int
    reader_id: int
    reader_name: str
    book_title: str
    issue_date: date
    return_date: date

    def _post_init_(self):
        if type(self.loan_id) is not int or self.loan_id <= 0:
            raise ValueError("ID выдачи должен быть положительным числом")

        if type(self.reader_id) is not int or self.reader_id <= 0:
            raise ValueError("ID читателя должен быть положительным числом")

        if not isinstance(self.reader_name, str) or not self.reader_name.strip():
            raise ValueError("Имя читателя не может быть пустым")

        if not isinstance(self.book_title, str) or not self.book_title.strip():
            raise ValueError("Название книги не может быть пустым")

        if not isinstance(self.issue_date, date):
            raise ValueError("Неверная дата выдачи")

        if not isinstance(self.return_date, date):
            raise ValueError("Неверная дата возврата")

        if self.return_date < self.issue_date:
            raise ValueError("Дата возврата не может быть раньше даты выдачи")
