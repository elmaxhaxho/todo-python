from managers.user_manager import UserManager
from managers.project_manager import ProjectManager
from managers.task_manager import TaskManager
from data_structures.hash_table import HashTable


def ask(label):
    return input(label).strip()


def show_project(project, users=None):
    if not project:
        return
    member_names = []
    if users:
        for member_id in project.get("members", []):
            member_names.append(users.display_name(member_id))
    print(f"Title: {project.get('title', '')}")
    print(f"Description: {project.get('description', '')}")
    print(f"Archived: {project.get('archived', False)}")
    if member_names:
        print(f"Members: {', '.join(member_names)}")
    else:
        print(f"Members: {len(project.get('members', []))}")
    print("-" * 55)


def show_projects(projects, users=None):
    if not projects:
        print("No projects found.")
        return
    for project in projects:
        show_project(project, users)


def show_task(task, users=None, projects=None):
    if not task:
        return
    project_title = task.get("projectTitle")
    if not project_title and projects is not None:
        project_title = projects.title_of(task.get("projectId"))
    assignee = task.get("assignedName")
    if not assignee and users is not None:
        assignee = users.display_name(task.get("assignedTo"))
    print(f"Title: {task.get('title', '')}")
    print(f"Project: {project_title or 'Unknown project'}")
    print(f"Status: {task.get('status', 'todo')}")
    print(f"Priority: {task.get('priority', 'medium')}")
    print(f"Due date: {task.get('dueDate') or 'Not set'}")
    print(f"Assigned to: {assignee or 'Unassigned'}")
    print("-" * 55)


def show_tasks(tasks, users=None, projects=None):
    if not tasks:
        print("No tasks found.")
        return
    grouped = {}
    for task in tasks:
        title = task.get("projectTitle")
        if not title and projects is not None:
            title = projects.title_of(task.get("projectId"))
        grouped.setdefault(title or "Unknown project", []).append(task)

    for project_title, project_tasks in grouped.items():
        print(f"\nProject: {project_title}")
        for task in project_tasks:
            show_task(task, users, projects)


def list_employee_names(users):
    employees = users.list_employees()
    if not employees:
        print("No employees yet.")
        return employees
    print("Employees:")
    for person in employees:
        print(f"  {person.get('name')} ({person.get('email')})")
    return employees


def list_project_titles(projects):
    items = projects.list_projects()
    if not items:
        print("No projects yet. Create a project first.")
        return items
    print("Projects:")
    for project in items:
        print(f"  {project.get('title')}")
    return items


def ask_existing_project(projects):
    while True:
        available = list_project_titles(projects)
        if not available:
            return None
        title = ask("Project title: ")
        project = projects.find_by_title(title)
        if project:
            return project
        print("That project does not exist. Try again.")


def ask_existing_employee(users, required=True):
    while True:
        list_employee_names(users)
        name = ask("Employee name" + ("" if required else " (blank to skip)") + ": ")
        if not name:
            if required:
                print("An employee name is required.")
                continue
            return None
        matches = users.find_by_name(name, role="employee")
        if not matches:
            print("That employee does not exist. Try again.")
            continue
        if len(matches) == 1:
            return matches[0]
        print("Several employees have that name. Enter their email.")
        email = ask("Employee email: ")
        for person in matches:
            if person.get("email") == email.strip().lower():
                return person
        print("No employee matched that name and email. Try again.")


def ask_existing_task(tasks, users, projects, assigned_to=None):
    while True:
        title = ask("Task title: ")
        if not title:
            print("Task title is required.")
            continue
        result = tasks.find_by_title(title, assigned_to=assigned_to)
        if not result:
            print("That task was not found. Try again, or leave blank after listing.")
            continue
        if isinstance(result, list):
            print("Several tasks have that title:")
            for task in result:
                print(f"  {task.get('title')} in project {projects.title_of(task.get('projectId'))}")
            project = ask_existing_project(projects)
            if not project:
                continue
            result = tasks.find_by_title(title, assigned_to=assigned_to, project_id=project["_id"])
            if isinstance(result, list):
                result = result[0]
            if not result:
                print("No task with that title in that project.")
                continue
        return result


def auth_menu():
    users = UserManager()
    empty = users.is_database_empty()

    print("\nTODO ACCOUNT")
    if empty:
        print("Database is empty. Sign up to become the first admin.")
        print("1. Sign up (first admin)")
        print("0. Exit")
    else:
        print("1. Log in")
        print("2. Sign up (only the first user can self-register)")
        print("0. Exit")

    choice = ask("Choose: ")

    if choice == "0":
        return False

    if empty and choice == "1":
        return signup_first_admin(users)

    if not empty and choice == "1":
        return login(users)

    if not empty and choice == "2":
        print("An admin already exists. Ask your admin to add you as an employee, then log in.")
        return None

    print("Invalid option.")
    return None


def signup_first_admin(users):
    print("\nSign up as first admin.")
    name = ask("Name: ")
    email = ask("Email: ")
    password = ask("Password: ")
    if not name or not email or not password:
        print("Name, email and password are required.")
        return None

    try:
        user = users.signup_first_admin(name, email, password)
    except Exception as error:
        print("Sign up failed:", error)
        return None

    print(f"Welcome, {user.get('name')}! You are the workspace admin.")
    return user


def login(users):
    print("\nLogin to your account.")
    email = ask("Email: ")
    password = ask("Password: ")
    user = users.login(email, password)
    if not user:
        print("Login failed. Check your email and password.")
        return None
    print(f"Welcome, {user.get('name')} ({user.get('role')})!")
    return user


def add_employee(users):
    name = ask("Employee name: ")
    if not name:
        print("Employee name is required.")
        return

    while True:
        email = ask("Employee email: ")
        if not email:
            print("Email is required.")
            continue
        if users.email_exists(email):
            print("A user with that email already exists. Enter a different email.")
            continue
        break

    password = ask("Temporary password: ")
    if not password:
        print("Password is required.")
        return

    users.create_user(name, email, password, "employee")
    print(f"Created employee {name}. They can log in with {email.strip().lower()}.")


def create_task_for_project(users, projects, tasks):
    project = ask_existing_project(projects)
    if not project:
        return

    title = ask("Task title: ")
    if not title:
        print("Task title is required.")
        return
    description = ask("Description (optional): ")
    employee = ask_existing_employee(users, required=False)
    assigned_id = employee["_id"] if employee else None
    priority = ask("Priority (high/medium/low): ").lower() or "medium"
    due_date = ask("Due date YYYY-MM-DD (blank if none): ")
    tasks.create_task(
        project["_id"], title, description, assigned_id, priority, due_date
    )
    assigned = employee.get("name") if employee else "Unassigned"
    print(f"Created task '{title}' in project '{project.get('title')}' assigned to {assigned}.")


def admin_menu(user):
    workspace_id = user["workspaceId"]
    users = UserManager(workspace_id)
    projects = ProjectManager(workspace_id)
    tasks = TaskManager(workspace_id)

    while True:
        print("\nADMIN MENU")
        print("1. List projects")
        print("2. Create project")
        print("3. List tasks")
        print("4. Create task and assign employee")
        print("5. Search task by title (Binary Search)")
        print("6. Sort tasks (Merge Sort)")
        print("7. View urgent tasks (Priority Queue)")
        print("8. List users (Hash Table demonstration)")
        print("9. Archive or restore task")
        print("10. Undo last task status change (Stack)")
        print("11. View waiting tasks (Linked Queue)")
        print("12. Add employee")
        print("13. List employees")
        print("0. Logout")
        choice = ask("Choose: ")

        try:
            if choice == "1":
                show_projects(projects.list_projects(include_archived=True), users)
            elif choice == "2":
                title = ask("Project title: ")
                description = ask("Description: ")
                if not title:
                    print("Project title is required.")
                    continue
                if projects.find_by_title(title):
                    print("A project with that title already exists.")
                    continue
                projects.create_project(title, description, user["_id"])
                print(f"Created project '{title}'.")
            elif choice == "3":
                show_tasks(tasks.list_tasks(include_archived=True), users, projects)
            elif choice == "4":
                create_task_for_project(users, projects, tasks)
            elif choice == "5":
                title = ask("Task title: ")
                result = tasks.search_task_binary_by_title(title)
                if result:
                    show_task(result, users, projects)
                else:
                    print("Task not found.")
                print("Binary Search: O(log n) after sorting by title.")
            elif choice == "6":
                print("1. Priority  2. Due date  3. Title")
                sort_choice = ask("Sort by: ")
                field = {"1": "priority", "2": "dueDate", "3": "title"}.get(sort_choice)
                if not field:
                    print("Invalid option.")
                    continue
                result = tasks.sort_tasks(field)
                show_tasks(result, users, projects)
                print("Merge Sort: O(n log n) time, O(n) auxiliary space.")
            elif choice == "7":
                show_tasks(tasks.urgent_tasks(), users, projects)
                print("Binary min-heap: push/pop O(log n), peek O(1).")
            elif choice == "8":
                table = HashTable()
                for person in users.list_users():
                    table.insert(person.get("name", "").lower(), person)
                print(f"Loaded {len(table)} users into the custom Hash Table.")
                lookup = ask("Enter a name to look up (blank to skip): ")
                if lookup:
                    found = table.search(lookup.lower())
                    if found:
                        print(found.get("name"), "|", found.get("email"), "|", found.get("role"))
                    else:
                        print("User not found in hash table.")
                print("Hash Table: average O(1) lookup; worst case O(n).")
            elif choice == "9":
                task = ask_existing_task(tasks, users, projects)
                action = ask("Archive (a) or restore (r)? ").lower()
                changed = tasks.archive_task(task["_id"], action == "a")
                print("Task updated." if changed else "No task was changed.")
            elif choice == "10":
                print("Previous status restored." if tasks.undo_status_change() else "Nothing to undo.")
            elif choice == "11":
                queue = tasks.waiting_queue()
                print(f"Waiting tasks: {len(queue)}")
                while not queue.is_empty():
                    task = queue.dequeue()
                    print(f"{task.get('title')} ({projects.title_of(task.get('projectId'))})")
                print("Linked Queue: enqueue/dequeue O(1).")
            elif choice == "12":
                add_employee(users)
            elif choice == "13":
                list_employee_names(users)
            elif choice == "0":
                return
            else:
                print("Invalid option.")
        except Exception as error:
            print("Error:", error)


def employee_menu(user):
    workspace_id = user["workspaceId"]
    users = UserManager(workspace_id)
    projects = ProjectManager(workspace_id)
    tasks = TaskManager(workspace_id)

    while True:
        print("\nEMPLOYEE MENU")
        print("1. View my projects")
        print("2. View my tasks")
        print("3. Search my task by title (Binary Search)")
        print("4. Update my task status")
        print("5. View my urgent tasks")
        print("0. Logout")
        choice = ask("Choose: ")

        try:
            if choice == "1":
                show_projects(projects.list_projects_for_employee(user["_id"]), users)
            elif choice == "2":
                show_tasks(tasks.list_tasks(assigned_to=user["_id"]), users, projects)
            elif choice == "3":
                title = ask("Task title: ")
                result = tasks.search_task_binary_by_title(title, assigned_to=user["_id"])
                if result and result.get("assignedTo") == user["_id"]:
                    show_task(result, users, projects)
                else:
                    print("Your task was not found.")
                print("Binary Search: O(log n) after sorting by title.")
            elif choice == "4":
                task = ask_existing_task(tasks, users, projects, assigned_to=user["_id"])
                print("Allowed statuses: todo, in-progress, done")
                status = ask("New status: ")
                changed = tasks.update_status(task["_id"], status, user["_id"])
                print("Task updated." if changed else "Task not found or not assigned to you.")
            elif choice == "5":
                mine = tasks.list_tasks(assigned_to=user["_id"])
                from data_structures.priority_queue import PriorityQueue
                from managers.task_manager import PRIORITY_NUMBER
                queue = PriorityQueue()
                for task in mine:
                    queue.push(PRIORITY_NUMBER.get(task.get("priority", "medium"), 2), task)
                ordered = []
                while not queue.is_empty():
                    ordered.append(queue.pop())
                show_tasks(ordered, users, projects)
            elif choice == "0":
                return
            else:
                print("Invalid option.")
        except Exception as error:
            print("Error:", error)
