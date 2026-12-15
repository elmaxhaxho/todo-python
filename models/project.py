def project_document(title, description, owner_id, workspace_id):
    return {
        "title": title.strip(),
        "description": description.strip(),
        "owner": owner_id,
        "workspaceId": workspace_id,
        "members": [owner_id],
        "tasks": [],
        "archived": False,
        "deleted": False,
    }
