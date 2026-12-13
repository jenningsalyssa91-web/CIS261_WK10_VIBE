#Alyssa Jennings
#CIS261
#VIBE Coding

import csv
import os
import sys
from math import isfinite
from typing import TypedDict


DATA_FILE = "student_grades.txt"


class StudentRecord(TypedDict):
    name: str
    id: str
    test1: float
    test2: float
    test3: float
    average: float
    grade: str


StudentRecords = list[StudentRecord]


def calculate_average(scores: tuple[float, float, float]) -> float:
    """Return the average of exactly three test scores."""
    return sum(scores) / 3


def calculate_letter_grade(average: float) -> str:
    """Convert a percentage average to a letter grade."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def create_student(
    name: str, student_id: str, test1: float, test2: float, test3: float
) -> StudentRecord:
    average = calculate_average((test1, test2, test3))
    return {
        "name": name,
        "id": student_id,
        "test1": test1,
        "test2": test2,
        "test3": test3,
        "average": average,
        "grade": calculate_letter_grade(average),
    }


def read_score(test_number: int) -> float:
    """Prompt until the user enters a valid test score from 0 through 100."""
    while True:
        try:
            score = float(input(f"Enter Test {test_number} score (0-100): "))
        except ValueError:
            print("Please enter a number.")
            continue

        if not isfinite(score) or not 0 <= score <= 100:
            print("Score must be between 0 and 100.")
            continue
        return round(score, 2)


def save_students(
    students: StudentRecords, file_path: str = DATA_FILE
) -> bool:
    try:
        with open(file_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, delimiter="|")
            for student in students:
                writer.writerow(
                    (
                        student["name"],
                        student["id"],
                        f"{student['test1']:.2f}",
                        f"{student['test2']:.2f}",
                        f"{student['test3']:.2f}",
                        f"{student['average']:.2f}",
                        student["grade"],
                    )
                )
    except OSError as error:
        print(f"Could not save student records to {file_path}: {error}")
        return False

    print(f"Saved {len(students)} student record(s) to {file_path}.")
    return True


def load_students(file_path: str = DATA_FILE) -> StudentRecords:
    students: StudentRecords = []
    try:
        with open(file_path, "r", newline="", encoding="utf-8") as file:
            reader = csv.reader(file, delimiter="|")
            for line_number, row in enumerate(reader, start=1):
                try:
                    if len(row) != 7:
                        raise ValueError("record must contain seven fields")
                    name = row[0].strip()
                    student_id = row[1].strip()
                    scores = tuple(float(value) for value in row[2:5])
                    saved_average = float(row[5])
                    saved_grade = row[6].strip()
                except (AttributeError, TypeError, ValueError):
                    print(f"Skipping invalid student record on line {line_number}.")
                    continue

                if (
                    not student_id
                    or not name
                    or any(record["id"] == student_id for record in students)
                    or any(
                        not isfinite(score) or not 0 <= score <= 100
                        for score in scores
                    )
                    or not isfinite(saved_average)
                ):
                    print(f"Skipping invalid student record on line {line_number}.")
                    continue

                student = create_student(name, student_id, *scores)
                if (
                    saved_average != float(f"{student['average']:.2f}")
                    or saved_grade != student["grade"]
                ):
                    print(f"Skipping invalid student record on line {line_number}.")
                    continue
                students.append(student)
    except FileNotFoundError:
        print(f"No saved records found at {file_path}; starting with an empty list.")
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        print(f"Could not load student records from {file_path}: {error}")
        return students

    print(f"Loaded {len(students)} student record(s) from {file_path}.")
    return students


def add_student(students: StudentRecords) -> bool:
    student_id = input("Enter student ID: ").strip()
    if not student_id:
        print("Student ID cannot be blank.")
        return False
    if any(student["id"] == student_id for student in students):
        print("A student with that ID already exists.")
        return False

    name = input("Enter student name: ").strip()
    if not name:
        print("Student name cannot be blank.")
        return False

    test_1 = read_score(1)
    test_2 = read_score(2)
    test_3 = read_score(3)
    students.append(create_student(name, student_id, test_1, test_2, test_3))
    print(f"Added {name} (ID: {student_id}).")
    return True


def show_student(student: StudentRecord) -> None:
    print(f"\n{student['name']} (ID: {student['id']})")
    print(f"  Test 1: {student['test1']:.2f}")
    print(f"  Test 2: {student['test2']:.2f}")
    print(f"  Test 3: {student['test3']:.2f}")
    print(f"  Average: {student['average']:.2f}")
    print(f"  Grade: {student['grade']}")


def view_student(students: StudentRecords) -> None:
    student_id = input("Enter student ID: ").strip()
    student = next(
        (record for record in students if record["id"] == student_id), None
    )
    if student is None:
        print("Student not found.")
        return
    show_student(student)


def view_all_students(students: StudentRecords) -> None:
    if not students:
        print("No student records found.")
        return

    headers = ("Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            student["name"],
            student["id"],
            f"{student['test1']:.2f}",
            f"{student['test2']:.2f}",
            f"{student['test3']:.2f}",
            f"{student['average']:.2f}",
            student["grade"],
        )
        for student in students
    ]
    widths = [
        max(len(header), *(len(row[index]) for row in rows))
        for index, header in enumerate(headers)
    ]

    def format_row(values: tuple[str, ...]) -> str:
        cells = " | ".join(
            f"{value:<{widths[index]}}" for index, value in enumerate(values)
        )
        return f"| {cells} |"

    print("\nStudent grade report")
    print(format_row(headers))
    print("+-" + "-+-".join("-" * width for width in widths) + "-+")
    for row in rows:
        print(format_row(row))


def show_class_statistics(students: StudentRecords) -> None:
    if not students:
        print("No student records available for class statistics.")
        return

    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)
    print("\nClass statistics")
    print(f"Highest average: {highest['average']:.2f} ({highest['name']})")
    print(f"Lowest average: {lowest['average']:.2f} ({lowest['name']})")
    print(f"Class average: {class_average:.2f}")


def search_student_by_name(students: StudentRecords) -> None:
    search_term = input("Enter all or part of the student's name: ").strip().casefold()
    if not search_term:
        print("Search name cannot be blank.")
        return

    matches = [
        student
        for student in students
        if search_term in student["name"].casefold()
    ]
    if not matches:
        print("No matching students found.")
        return

    for student in matches:
        show_student(student)


def read_menu_choice() -> str:
    prompt = "Choose an option (or press ESC to exit): "
    if not sys.stdin.isatty():
        try:
            choice = input(prompt).strip()
        except EOFError:
            return "ESC"
        return "ESC" if choice.casefold() == "esc" else choice

    print(prompt, end="", flush=True)
    if os.name == "nt":
        import msvcrt

        choice = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)

    if choice == "\x1b":
        print("ESC")
        return "ESC"
    print(choice)
    return choice


def main() -> None:
    students = load_students()

    while True:
        print(
            "\nStudent Records"
            "\n1. Add student"
            "\n2. View student record"
            "\n3. Display all students"
            "\n4. Class statistics"
            "\n5. Search student by name"
            "\n6. Save records"
            "\n7. Exit (or press ESC)"
        )
        choice = read_menu_choice()

        if choice in ("7", "ESC"):
            save_students(students)
            print("Goodbye.")
            break
        if choice == "1":
            if add_student(students):
                save_students(students)
        elif choice == "2":
            view_student(students)
        elif choice == "3":
            view_all_students(students)
        elif choice == "4":
            show_class_statistics(students)
        elif choice == "5":
            search_student_by_name(students)
        elif choice == "6":
            save_students(students)
        else:
            print("Please choose 1-7 or press ESC to exit.")


if __name__ == "__main__":
    main()
