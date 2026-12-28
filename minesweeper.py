"""Minesweeper game engine and knowledge-based AI (CS50-style API)."""
import random


class Minesweeper:
    def __init__(self, height=8, width=8, mines=8):
        self.height = height
        self.width = width
        self.mines = set()
        self.board = [[False for _ in range(width)] for _ in range(height)]
        while len(self.mines) != mines:
            cell = (random.randrange(height), random.randrange(width))
            if cell not in self.mines:
                self.mines.add(cell)
        for i, j in self.mines:
            self.board[i][j] = True
        self.mines_found = set()

    def print(self):
        for i in range(self.height):
            print("-" * (self.width * 2 + 1))
            print("|" + "|".join("X" if self.board[i][j] else " " for j in range(self.width)) + "|")
        print("-" * (self.width * 2 + 1))

    def is_mine(self, cell):
        i, j = cell
        return self.board[i][j]

    def nearby_mines(self, cell):
        count = 0
        for i in range(cell[0] - 1, cell[0] + 2):
            for j in range(cell[1] - 1, cell[1] + 2):
                if (i, j) == cell:
                    continue
                if 0 <= i < self.height and 0 <= j < self.width and self.board[i][j]:
                    count += 1
        return count

    def won(self):
        return self.mines_found == self.mines


class Sentence:
    def __init__(self, cells, count):
        self.cells = set(cells)
        self.count = count

    def __eq__(self, other):
        return isinstance(other, Sentence) and self.cells == other.cells and self.count == other.count

    def __str__(self):
        return f"{self.cells} = {self.count}"

    def known_mines(self):
        return set(self.cells) if self.cells and self.count == len(self.cells) else set()

    def known_safes(self):
        return set(self.cells) if self.count == 0 else set()

    def mark_mine(self, cell):
        if cell in self.cells:
            self.cells.remove(cell)
            self.count -= 1

    def mark_safe(self, cell):
        self.cells.discard(cell)


class MinesweeperAI:
    def __init__(self, height=8, width=8):
        self.height = height
        self.width = width
        self.moves_made = set()
        self.mines = set()
        self.safes = set()
        self.knowledge = []

    def mark_mine(self, cell):
        if cell in self.mines:
            return
        self.mines.add(cell)
        for sentence in self.knowledge:
            sentence.mark_mine(cell)

    def mark_safe(self, cell):
        if cell in self.safes:
            return
        self.safes.add(cell)
        for sentence in self.knowledge:
            sentence.mark_safe(cell)

    def _clean_knowledge(self):
        self.knowledge = [s for s in self.knowledge if s.cells]
        unique = []
        for sentence in self.knowledge:
            if sentence not in unique:
                unique.append(sentence)
        self.knowledge = unique

    def add_knowledge(self, cell, count):
        self.moves_made.add(cell)
        self.mark_safe(cell)
        neighbors = set()
        known_neighbor_mines = 0
        for i in range(cell[0] - 1, cell[0] + 2):
            for j in range(cell[1] - 1, cell[1] + 2):
                neighbor = (i, j)
                if neighbor == cell or not (0 <= i < self.height and 0 <= j < self.width):
                    continue
                if neighbor in self.mines:
                    known_neighbor_mines += 1
                elif neighbor not in self.safes:
                    neighbors.add(neighbor)
        new_sentence = Sentence(neighbors, count - known_neighbor_mines)
        if new_sentence.cells:
            self.knowledge.append(new_sentence)

        changed = True
        while changed:
            changed = False
            self._clean_knowledge()
            for sentence in list(self.knowledge):
                for mine in sentence.known_mines().copy():
                    before = len(self.mines)
                    self.mark_mine(mine)
                    changed |= len(self.mines) != before
                for safe in sentence.known_safes().copy():
                    before = len(self.safes)
                    self.mark_safe(safe)
                    changed |= len(self.safes) != before
            self._clean_knowledge()
            current = list(self.knowledge)
            inferred = []
            for a in current:
                for b in current:
                    if a is b or not a.cells < b.cells:
                        continue
                    difference = Sentence(b.cells - a.cells, b.count - a.count)
                    if difference.cells and difference not in self.knowledge and difference not in inferred:
                        inferred.append(difference)
                        changed = True
            self.knowledge.extend(inferred)

    def make_safe_move(self):
        choices = self.safes - self.moves_made
        return sorted(choices)[0] if choices else None

    def make_random_move(self):
        choices = [(i, j) for i in range(self.height) for j in range(self.width)
                   if (i, j) not in self.moves_made and (i, j) not in self.mines]
        return random.choice(choices) if choices else None
