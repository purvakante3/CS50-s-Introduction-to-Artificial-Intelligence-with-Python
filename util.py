class Node:
    """A node in a search tree."""

    def __init__(self, state, parent, action):
        self.state = state
        self.parent = parent
        self.action = action


class StackFrontier:
    """Frontier with last-in, first-out behavior."""

    def __init__(self):
        self.frontier = []

    def add(self, node):
        self.frontier.append(node)

    def contains_state(self, state):
        return any(node.state == state for node in self.frontier)

    def empty(self):
        return len(self.frontier) == 0

    def remove(self):
        if self.empty():
            raise Exception("Empty frontier")
        return self.frontier.pop()


class QueueFrontier(StackFrontier):
    """Frontier with first-in, first-out behavior."""

    def remove(self):
        if self.empty():
            raise Exception("Empty frontier")
        return self.frontier.pop(0)
