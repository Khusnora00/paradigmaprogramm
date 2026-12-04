from random import Random


FACULTIES = [
    "Инженерный",
    "Экономический",
    "IT",
    "Гуманитарный"
]

SECTIONS = [
    "Бег",
    "Плавание",
    "Лёгкая атлетика"
]


def generate_students(count, seed=18):
    """
    Генерирует студентов с результатами
    спортивных испытаний.
    """

    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise ValueError("Количество студентов должно быть >= 0")

    rng = Random(seed)

    students = []

    for i in range(count):

        student = {
            "id": i + 1,
            "name": f"Student_{i + 1}",

            "faculty": FACULTIES[i % len(FACULTIES)],

            "section": SECTIONS[i % len(SECTIONS)],

            "results": {
                "speed": rng.randint(7, 14),
                "endurance": rng.randint(35, 90),
                "strength": rng.randint(8, 25)
            },

            "norms": {
                "speed": 10,
                "endurance": 60,
                "strength": 15
            }
        }

        students.append(student)

    return students 