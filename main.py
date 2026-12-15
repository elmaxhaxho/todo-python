from database.connection import connect_database, close_database
from interface.menu import auth_menu, admin_menu, employee_menu


def main():
    print("=" * 55)
    print("TODO App - PROJECT AND TASK MANAGEMENT")
    print("=" * 55)

    try:
        db = connect_database()
        print("Connected to MongoDB database:", db.name)
    except Exception as error:
        print("Could not connect to MongoDB:", error)
        print("Check your .env file and MongoDB connection.")
        return

    try:
        while True:
            user = auth_menu()
            if user is False:
                break
            if not user:
                continue

            if user.get("role") == "admin":
                admin_menu(user)
            else:
                employee_menu(user)
    finally:
        close_database()
        print("Goodbye!")


if __name__ == "__main__":
    main()
