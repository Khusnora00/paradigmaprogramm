from registration import register_students


def main():

    students = [
        f"Student_{i}" for i in range(1, 21)
    ]

    results = register_students(
        students,
        main_places=5,
        reserve_places=0
    )

    accepted = sum(
        status == "Основное место"
        for _, status in results
    )

    assert accepted == 5

    print("\nПроверка Lock пройдена!")


if __name__ == "__main__":
    main()