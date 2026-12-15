class PriorityQueue:
# Min-heap priority queue. Lower numeric priority is more urgent

    def __init__(self):
        self.heap = []

    def __len__(self):
        return len(self.heap)

    def is_empty(self):
        return len(self.heap) == 0

    def peek(self):
        return self.heap[0] if self.heap else None

    def push(self, priority, item):
        entry = (priority, len(self.heap), item)
        self.heap.append(entry)
        self._sift_up(len(self.heap) - 1)

    def pop(self):
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()[2]

        result = self.heap[0][2]
        self.heap[0] = self.heap.pop()
        self._sift_down(0)
        return result

    def _sift_up(self, index):
        while index > 0:
            parent = (index - 1) // 2
            if self.heap[parent][:2] <= self.heap[index][:2]:
                break
            self.heap[parent], self.heap[index] = self.heap[index], self.heap[parent]
            index = parent

    def _sift_down(self, index):
        size = len(self.heap)
        while True:
            left = 2 * index + 1
            right = 2 * index + 2
            smallest = index

            if left < size and self.heap[left][:2] < self.heap[smallest][:2]:
                smallest = left
            if right < size and self.heap[right][:2] < self.heap[smallest][:2]:
                smallest = right
            if smallest == index:
                break

            self.heap[index], self.heap[smallest] = self.heap[smallest], self.heap[index]
            index = smallest
