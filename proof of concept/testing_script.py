import random


class MinesweeperGenerator:
    def __init__(self, rows, cols, mines):
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.board = [[0 for _ in range(cols)] for _ in range(rows)]
        self.generate_board()

    def is_valid(self, i, j):
        return 0 <= i < self.rows and 0 <= j < self.cols

    def place_mines(self):
        mine_positions = random.sample(range(self.rows * self.cols), self.mines)
        for pos in mine_positions:
            i, j = divmod(pos, self.cols)
            self.board[i][j] = -1  # Mark as a mine

    def count_mines_around(self, i, j):
        count = 0
        for x in [-1, 0, 1]:
            for y in [-1, 0, 1]:
                ni, nj = i + x, j + y
                if self.is_valid(ni, nj) and self.board[ni][nj] == -1:
                    count += 1
        return count

    def generate_board(self):
        self.place_mines()
        for i in range(self.rows):
            for j in range(self.cols):
                if self.board[i][j] != -1:
                    self.board[i][j] = self.count_mines_around(i, j)

    def get_board(self):
        return self.board


# Define the dimensions and number of mines for the Minesweeper board
rows = 5
cols = 5
mines = 7

generator = MinesweeperGenerator(rows, cols, mines)
board = generator.get_board()
ground_truth = generator.get_board()  # Store the ground truth board

print("Ground Truth Minesweeper Board:")
for row in ground_truth:
    print(' '.join(['M' if cell == -1 else str(cell) for cell in row]))

print("\nAI's Minesweeper Board:")
for row in board:
    print(' '.join([' ' if cell == 0 else 'M' if cell == -1 else str(cell) for cell in row]))

# Now, you can use your MinesweeperSolver to solve the generated board.
