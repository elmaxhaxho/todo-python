import re
from bson import ObjectId
from database.collections import get_collections
from models.project import project_document

class ProjectManager:
    def __init__(self, workspace_id):
        self.projects = get_collections()["projects"]
        self.workspace_id = workspace_id

    def list_projects(self, include_archived=False):
        query = {"workspaceId": self.workspace_id, "deleted": {"$ne": True}}
        if not include_archived:
            query["archived"] = {"$ne": True}
        return list(self.projects.find(query).sort("_id", -1))

    def list_projects_for_employee(self, employee_id, include_archived=False):
        query = {
            "workspaceId": self.workspace_id,
            "deleted": {"$ne": True},
            "members": employee_id,
        }
        if not include_archived:
            query["archived"] = {"$ne": True}
        return list(self.projects.find(query).sort("_id", -1))

    def create_project(self, title, description, owner_id):
        doc = project_document(title, description, owner_id, self.workspace_id)
        return self.projects.insert_one(doc).inserted_id

    def archive_project(self, project_id, archived=True):
        result = self.projects.update_one(
            {"_id": ObjectId(str(project_id)), "workspaceId": self.workspace_id},
            {"$set": {"archived": archived}}
        )
        return result.modified_count > 0

    def add_member(self, project_id, user_id):
        result = self.projects.update_one(
            {"_id": ObjectId(str(project_id)), "workspaceId": self.workspace_id},
            {"$addToSet": {"members": user_id}}
        )
        return result.matched_count > 0

    def get_project(self, project_id):
        return self.projects.find_one({
            "_id": ObjectId(str(project_id)),
            "workspaceId": self.workspace_id,
            "deleted": {"$ne": True}
        })

    def find_by_title(self, title):
        return self.projects.find_one({
            "workspaceId": self.workspace_id,
            "deleted": {"$ne": True},
            "title": {"$regex": f"^{re.escape(title.strip())}$", "$options": "i"},
        })

    def title_of(self, project_id):
        project = self.get_project(project_id)
        return project.get("title", "Unknown project") if project else "Unknown project"
