import re
from bson import ObjectId
from database.collections import get_collections
from models.task import task_document
from algorithms.merge_sort import merge_sort
from algorithms.binary_search import binary_search_by_id, binary_search_by_key
from data_structures.hash_table import HashTable
from data_structures.priority_queue import PriorityQueue
from data_structures.stack import Stack
from data_structures.queue import LinkedQueue

PRIORITY_NUMBER = {"high": 1, "medium": 2, "low": 3}

class TaskManager:
    def __init__(self, workspace_id):
        collections = get_collections()
        self.tasks = collections["tasks"]
        self.projects = collections["projects"]
        self.workspace_id = workspace_id
        self.undo_history = Stack()

    def list_tasks(self, include_archived=False, assigned_to=None):
        query = {"workspaceId": self.workspace_id, "deleted": {"$ne": True}}
        if not include_archived:
            query["archived"] = {"$ne": True}
        if assigned_to is not None:
            query["assignedTo"] = assigned_to
        return list(self.tasks.find(query))

    def create_task(self, project_id, title, description, assigned_to,
                    priority="medium", due_date="", label="General"):
        project = self.projects.find_one({
            "_id": ObjectId(str(project_id)),
            "workspaceId": self.workspace_id,
            "deleted": {"$ne": True}
        })
        if not project:
            raise ValueError("That project does not exist.")

        if priority.lower() not in PRIORITY_NUMBER:
            raise ValueError("Priority must be high, medium or low.")

        doc = task_document(
            project["_id"], self.workspace_id, title, description,
            assigned_to, priority, due_date, label
        )
        task_id = self.tasks.insert_one(doc).inserted_id
        updates = {"$addToSet": {"tasks": task_id}}
        if assigned_to is not None:
            updates["$addToSet"]["members"] = assigned_to
        self.projects.update_one({"_id": project["_id"]}, updates)
        return task_id

    def update_status(self, task_id, new_status, employee_id=None):
        if new_status not in ("todo", "in-progress", "done"):
            raise ValueError("Status must be todo, in-progress or done.")

        query = {"_id": ObjectId(str(task_id)), "workspaceId": self.workspace_id}
        if employee_id is not None:
            query["assignedTo"] = employee_id
        task = self.tasks.find_one(query)
        if not task:
            return False

        self.undo_history.push({
            "_id": task["_id"],
            "old_status": task.get("status", "todo")
        })
        self.tasks.update_one(query, {"$set": {"status": new_status}})
        return True

    def undo_status_change(self):
        previous = self.undo_history.pop()
        if previous is None:
            return False
        result = self.tasks.update_one(
            {"_id": previous["_id"], "workspaceId": self.workspace_id},
            {"$set": {"status": previous["old_status"]}}
        )
        return result.matched_count > 0

    def archive_task(self, task_id, archived=True):
        result = self.tasks.update_one(
            {"_id": ObjectId(str(task_id)), "workspaceId": self.workspace_id},
            {"$set": {"archived": archived}}
        )
        return result.modified_count > 0

    def search_task_binary(self, task_id):
        tasks = self.list_tasks(include_archived=True)
        ordered = merge_sort(tasks, key=lambda task: str(task["_id"]))
        return binary_search_by_id(ordered, task_id)

    def find_by_title(self, title, assigned_to=None, project_id=None):
        query = {
            "workspaceId": self.workspace_id,
            "deleted": {"$ne": True},
            "title": {"$regex": f"^{re.escape(title.strip())}$", "$options": "i"},
        }
        if assigned_to is not None:
            query["assignedTo"] = assigned_to
        if project_id is not None:
            query["projectId"] = project_id
        matches = list(self.tasks.find(query))
        if len(matches) == 1:
            return matches[0]
        return None if not matches else matches

    def search_task_binary_by_title(self, title, assigned_to=None):
        tasks = self.list_tasks(include_archived=True, assigned_to=assigned_to)
        ordered = merge_sort(tasks, key=lambda task: task.get("title", "").lower())
        return binary_search_by_key(ordered, title, lambda task: task.get("title", ""))

    def update_status_by_title(self, title, new_status, employee_id=None, project_id=None):
        task = self.find_by_title(title, assigned_to=employee_id, project_id=project_id)
        if isinstance(task, list):
            return task
        if not task:
            return False
        return self.update_status(task["_id"], new_status, employee_id)

    def archive_task_by_title(self, title, archived=True, project_id=None):
        task = self.find_by_title(title, project_id=project_id)
        if isinstance(task, list):
            return task
        if not task:
            return False
        return self.archive_task(task["_id"], archived)

    def build_task_hash_table(self):
        table = HashTable()
        for task in self.list_tasks(include_archived=True):
            table.insert(str(task["_id"]), task)
        return table

    def sort_tasks(self, field="priority"):
        tasks = self.list_tasks()
        if field == "priority":
            return merge_sort(tasks, key=lambda task: (
                PRIORITY_NUMBER.get(task.get("priority", "medium"), 2),
                task.get("title", "").lower()
            ))
        if field == "dueDate":
            return merge_sort(tasks, key=lambda task: (
                task.get("dueDate") or "9999-12-31",
                task.get("title", "").lower()
            ))
        if field == "title":
            return merge_sort(tasks, key=lambda task: task.get("title", "").lower())
        raise ValueError("Unsupported sort field.")

    def urgent_tasks(self):
        queue = PriorityQueue()
        for task in self.list_tasks():
            priority = PRIORITY_NUMBER.get(task.get("priority", "medium"), 2)
            queue.push(priority, task)
        result = []
        while not queue.is_empty():
            result.append(queue.pop())
        return result

    def waiting_queue(self):
        queue = LinkedQueue()
        for task in self.list_tasks():
            if task.get("status", "todo") == "todo":
                queue.enqueue(task)
        return queue
