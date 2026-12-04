import unittest

from data_generator import generate_students
from workers import (
    check_student,
    summarize_block,
    combine_results,
    make_blocks
)
from registration import register_students


class TestSportsSections(unittest.TestCase):

    def test_generate_students(self):
        students = generate_students(10)
        self.assertEqual(len(students), 10)

    def test_reproducible_data(self):
        first = generate_students(10, seed=18)
        second = generate_students(10, seed=18)
        self.assertEqual(first, second)

    def test_empty_data(self):
        result = summarize_block([])

        self.assertEqual(result["count"], 0)
        self.assertEqual(result["admitted"], 0)

    def test_student_admission(self):

        student = {
            "results": {
                "speed": 10,
                "endurance": 60,
                "strength": 15
            },
            "norms": {
                "speed": 10,
                "endurance": 60,
                "strength": 15
            }
        }

        self.assertTrue(check_student(student))

    def test_student_not_admitted(self):

        student = {
            "results": {
                "speed": 8,
                "endurance": 50,
                "strength": 10
            },
            "norms": {
                "speed": 10,
                "endurance": 60,
                "strength": 15
            }
        }

        self.assertFalse(check_student(student))

    def test_blocks(self):

        students = generate_students(20)
        blocks = make_blocks(students, 5)

        self.assertEqual(len(blocks), 4)

    def test_invalid_block_size(self):

        with self.assertRaises(ValueError):
            make_blocks([1, 2, 3], 0)

    def test_combine_results(self):

        students = generate_students(10)

        direct = summarize_block(students)

        blocks = make_blocks(students, 3)

        parts = [
            summarize_block(block)
            for block in blocks
        ]

        combined = combine_results(parts)

        self.assertEqual(
            direct["count"],
            combined["count"]
        )

        self.assertEqual(
            direct["admitted"],
            combined["admitted"]
        )

    def test_registration(self):

        students = list(range(20))

        results = register_students(
            students, 5, 3
        )

        self.assertEqual(len(results), 20)

        accepted = sum(
            status == "Основное место"
            for _, status in results
        )

        reserve = sum(
            status == "Резерв"
            for _, status in results
        )

        self.assertEqual(accepted, 5)
        self.assertEqual(reserve, 3)

    def test_invalid_students_count(self):

        with self.assertRaises(ValueError):
            generate_students(-5)


if __name__ == "__main__":
    unittest.main(verbosity=2) 