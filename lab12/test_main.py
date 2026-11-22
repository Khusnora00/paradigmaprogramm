import asyncio
import unittest

from main import process_file, validate_record


class Lab12Tests(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):

        self.state = {"accepted_size": 0.0}
        self.lock = asyncio.Lock()
        self.limit = 10.0

   
    async def test_valid_file(self):

        record = {
            "student": "Алия",
            "file": "work.pdf",
            "size": 3,
            "delay": 0
        }

        result = await process_file(
            record, self.state, self.lock, self.limit
        )

        self.assertEqual(result["status"], "проверен")

   
    async def test_empty_student_name(self):

        record = {
            "student": "",
            "file": "work.pdf",
            "size": 2
        }

        with self.assertRaises(ValueError):
            validate_record(record)

   
    async def test_empty_filename(self):

        record = {
            "student": "Алия",
            "file": " ",
            "size": 2
        }

        with self.assertRaises(ValueError):
            validate_record(record)

    
    async def test_invalid_size(self):

        for size in (0, -1):

            record = {
                "student": "Алия",
                "file": "work.pdf",
                "size": size
            }

            with self.assertRaises(ValueError):
                validate_record(record)

    
    async def test_total_size_limit(self):

        first = {
            "student": "Алия",
            "file": "a.pdf",
            "size": 8,
            "delay": 0
        }

        second = {
            "student": "Дамир",
            "file": "b.pdf",
            "size": 5,
            "delay": 0
        }

        await process_file(
            first, self.state, self.lock, self.limit
        )

        with self.assertRaises(ValueError):
            await process_file(
                second, self.state, self.lock, self.limit
            )

   
    async def test_timeout(self):

        record = {
            "student": "Руслан",
            "file": "slow.pdf",
            "size": 1,
            "delay": 0.8
        }

        with self.assertRaises(TimeoutError):
            await process_file(
                record, self.state, self.lock, self.limit
            )


    async def test_invalid_size_type(self):

        record = {
            "student": "Алия",
            "file": "work.pdf",
            "size": "large"
        }

        with self.assertRaises(ValueError):
            validate_record(record)


if __name__ == "__main__":
    unittest.main(verbosity=2) 