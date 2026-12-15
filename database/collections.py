from database.connection import connect_database

def get_collections():
    db = connect_database()
    return {
        "users": db["users"],
        "projects": db["projects"],
        "tasks": db["tasks"],
        "clients": db["clients"],
    }


def ensure_indexes():
    collections = get_collections()
    collections["users"].create_index("email", unique=True)
    collections["projects"].create_index("workspaceId")
    collections["tasks"].create_index("workspaceId")
    collections["tasks"].create_index("assignedTo")

