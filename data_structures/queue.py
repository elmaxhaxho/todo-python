class _Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedQueue:
    # FIFO queue implemented with a linked list

    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, value):
        node = _Node(value)
        if self.rear is None:
            self.front = node
            self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self.size += 1

    def dequeue(self):
        if self.front is None:
            return None
        value = self.front.value
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return value

    def is_empty(self):
        return self.front is None

    def __len__(self):
        return self.size
