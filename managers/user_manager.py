import re
import bcrypt
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from database.collections import get_collections


class UserManager:
    def __init__(self, workspace_id=None):
        self.users = get_collections()["users"]
        self.workspace_id = workspace_id

    def is_database_empty(self):
        return self.users.count_documents({}) == 0

    def find_by_email(self, email):
        return self.users.find_one({"email": email.strip().lower()})

    def email_exists(self, email):
        return self.find_by_email(email) is not None

    def find_by_name(self, name, role=None):
        query = {
            "name": {"$regex": f"^{re.escape(name.strip())}$", "$options": "i"}
        }
        if role:
            query["role"] = role
        if self.workspace_id is not None:
            query["workspaceId"] = self.workspace_id
        return list(self.users.find(query, {"password": 0}))

    def find_employee_by_name(self, name):
        matches = self.find_by_name(name, role="employee")
        if len(matches) == 1:
            return matches[0]
        return None if not matches else matches

    def display_name(self, user_id):
        if user_id is None:
            return "Unassigned"
        user = self.find_by_id(user_id)
        return user.get("name", "Unknown") if user else "Unknown"

    def login(self, email, password):
        user = self.find_by_email(email)
        if not user:
            return None

        stored = user.get("password", "")
        try:
            valid = bcrypt.checkpw(password.encode("utf-8"), stored.encode("utf-8"))
        except (ValueError, TypeError):
            valid = False

        return user if valid else None

    def signup_first_admin(self, name, email, password):
        if not self.is_database_empty():
            raise ValueError("Users already exist. Ask an admin to add you as an employee.")

        workspace_id = ObjectId()
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        document = {
            "name": name.strip(),
            "email": email.strip().lower(),
            "password": hashed,
            "role": "admin",
            "workspaceId": workspace_id,
        }
        inserted_id = self.users.insert_one(document).inserted_id
        return self.users.find_one({"_id": inserted_id})

    def list_users(self):
        query = {}
        if self.workspace_id is not None:
            query["workspaceId"] = self.workspace_id
        return list(self.users.find(query, {"password": 0}).sort("name", 1))

    def list_employees(self):
        query = {"role": "employee"}
        if self.workspace_id is not None:
            query["workspaceId"] = self.workspace_id
        return list(self.users.find(query, {"password": 0}).sort("name", 1))

    def create_user(self, name, email, password, role):
        if self.workspace_id is None:
            raise ValueError("Workspace is required to create a user.")
        if role not in ("admin", "employee"):
            raise ValueError("Role must be admin or employee.")
        if self.email_exists(email):
            raise ValueError("A user with that email already exists.")

        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        document = {
            "name": name.strip(),
            "email": email.strip().lower(),
            "password": hashed,
            "role": role,
            "workspaceId": self.workspace_id,
        }
        try:
            return self.users.insert_one(document).inserted_id
        except DuplicateKeyError:
            raise ValueError("A user with that email already exists.")

    def find_by_id(self, user_id):
        query = {"_id": ObjectId(str(user_id))}
        if self.workspace_id is not None:
            query["workspaceId"] = self.workspace_id
        return self.users.find_one(query, {"password": 0})
