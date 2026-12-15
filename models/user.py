def public_user(user):
    if not user:
        return None
    return {
        "_id": user.get("_id"),
        "name": user.get("name", ""),
        "email": user.get("email", ""),
        "role": user.get("role", "employee"),
        "workspaceId": user.get("workspaceId"),
    }
