import random

class MinesweeperGenerator:
    def __init__(self, rows, cols, mines):
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.board = [[0 for _ in range(cols)] for _ in range(rows)]

    def is_valid(self, i, j):
        return 0 <= i < self.rows and 0 <= j < self.cols


    def place_mines(self, start_pos):
        num_mines_placed = 0
        while num_mines_placed < self.mines:
            mine_position = (random.randint(0, self.rows), random.randint(0, self.cols))
            x, y = mine_position
            self.board[x][y] = 'X'  # Mark as a mine
            num_mines_placed += 1

    def count_mines_around(self, i, j):
        count = 0
        for x in [-1, 0, 1]:
            for y in [-1, 0, 1]:
                ni, nj = i + x, j + y
                if self.is_valid(ni, nj) and self.board[ni][nj] == 'X':
                    count += 1
        return count

    def generate_board(self, start_pos):
        self.place_mines(start_pos)
        for i in range(self.rows):
            for j in range(self.cols):
                if self.board[i][j] != -1:
                    self.board[i][j] = self.count_mines_around(i, j)

    def get_board(self):
        return self.board

class MinesweeperSolver:
    def __init__(self, rows, cols, bombs):
        self.rows = rows
        self.cols = cols
        self.bombs = bombs
        self.flags = 0
        self.board = [['#' for col in range(cols)] for row in range(rows)]

    def first_move(self):
        x = random.randint(0, self.rows)
        y = random.randint(0, self.cols)
        return x, y


class MinesweeperGameManager:
    def __init__(self, rows, cols, bombs):
        self.__generator__ = MinesweeperGenerator(rows, cols, bombs)
        self.solver = MinesweeperSolver(rows, cols, bombs)
        self.board = self.__generator__.generate_board(self.solver.first_move())
