def binary_search_by_id(sorted_items, target_id):
    """Find an item by its MongoDB ObjectId string in an ID-sorted list.

    Returns the item or None. The input must already be sorted by str(_id).
    """
    return binary_search_by_key(sorted_items, str(target_id), lambda item: str(item.get("_id")))


def binary_search_by_key(sorted_items, target, key):
    """Find an item in a list already sorted by the given key function."""
    low = 0
    high = len(sorted_items) - 1
    target_value = str(target).strip().lower()

    while low <= high:
        middle = (low + high) // 2
        current = str(key(sorted_items[middle])).strip().lower()

        if current == target_value:
            return sorted_items[middle]
        if current < target_value:
            low = middle + 1
        else:
            high = middle - 1

    return None
