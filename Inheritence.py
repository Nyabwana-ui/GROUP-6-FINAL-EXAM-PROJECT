from users import Administrator, Student, Treasurer
def main():
    people = (
        Student("A Student", "S001"),
        Administrator("An Admin", "admin"),
        Treasurer("A Treasurer", "treasurer"),
    )
    for person in people:
        print(f"{person.full_name}: {person.describe_role()}")


if __name__ == "__main__":
    main()