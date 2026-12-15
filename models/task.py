def task_document(project_id, workspace_id, title, description, assigned_to,
                  priority="medium", due_date="", label="General"):
    return {
        "projectId": project_id,
        "workspaceId": workspace_id,
        "title": title.strip(),
        "description": description.strip(),
        "status": "todo",
        "label": label.strip() or "General",
        "assignedTo": assigned_to,
        "archived": False,
        "deleted": False,
        "priority": priority.lower(),
        "dueDate": due_date.strip(),
    }
