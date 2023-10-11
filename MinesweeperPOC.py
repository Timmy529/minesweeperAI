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
            mine_position = (random.randint(0, self.rows - 1), random.randint(0, self.cols - 1))
            x, y = mine_position
            if self.board[x][y] != 'X' and not self.is_near_start(start_pos, mine_position):
                self.board[x][y] = 'X'  # Mark as a mine
                num_mines_placed += 1

    def is_near_start(self, start_pos, mine_position):
        i, j = start_pos
        x, y = mine_position
        return abs(x - i) <= 1 and abs(y - j) <= 1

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
                if self.board[i][j] != 'X':
                    self.board[i][j] = str(self.count_mines_around(i, j))

    def print_board(self):
        for row in self.board:
            print(' '.join([str(cell) for cell in row]))

class MinesweeperGameManager:
    def __init__(self, rows, cols, bombs):
        self.rows = rows
        self.cols = cols
        self.bombs = bombs
        self.generator = MinesweeperGenerator(self.rows, self.cols, self.bombs)
        self.board = [['#' for _ in range(cols)] for _ in range(rows)]

    def is_valid(self, i, j):
        return 0 <= i < self.rows and 0 <= j < self.cols

    def start_game(self, first_move):
        self.generator.generate_board(first_move)
        print("Generated Board:")
        self.generator.print_board()
        x, y = first_move
        print("first_move: "+str(x)+", "+str(y))
        self.reveal(x, y)
        return self.board

    def update_board(self, x, y):
        tile = self.generator.board[x][y]
        self.board[x][y] = tile
        if tile == 'X':
            print("Final Board:")
            self.print_board()
            print("Failed!")
            exit(0)
        elif tile == '0':
            for adj_x in [-1, 0, 1]:
                for adj_y in [-1, 0, 1]:
                    if self.is_valid(x+adj_x, y+adj_y) and self.board[x+adj_x][y+adj_y] == '#':
                        self.update_board(x+adj_x, y+adj_y)

    def check_win(self):
        for x in range(self.rows):
            for y in range(self.cols):
                if self.board[x][y] == '#':
                    return False
        for x in range(self.rows):
            for y in range(self.cols):
                if self.board[x][y] == 'F' and self.generator.board[x][y] != 'X':
                    return False
                if self.generator.board[x][y] == 'X' and self.board[x][y] != 'F':
                    return False

        print("Success!")
        exit()

    def flag(self, x, y):
        if self.is_valid(x, y) and self.board[x][y] == "#":
            self.board[x][y] = "F"
            self.print_board()
            print()
            self.check_win()
            return self.board
        else:
            print("invalid move!")

    def unflag(self, x, y):
        if self.is_valid(x, y) and self.board[x][y] == "F":
            self.board[x][y] = "#"
            self.print_board()
            print()
            self.check_win()
            return self.board
        else:
            print("invalid move!")


    def reveal(self, x, y):
        if self.is_valid(x, y) and self.board[x][y] == "#":
            self.update_board(x, y)
            self.print_board()
            print()
            self.check_win()
            return self.board
        else:
            print("invalid move!")

    def print_board(self):
        for row in self.board:
            print(' '.join([str(cell) for cell in row]))

class MinesweeperSolver:
    def __init__(self, rows, cols, bombs, game):
        self.rows = rows
        self.cols = cols
        self.bombs = bombs
        self.flag_count = 0
        self.game = game
        self.flags = []
        self.board = [['#' for col in range(cols)] for row in range(rows)]

    def is_valid(self, i, j):
        return 0 <= i < self.rows and 0 <= j < self.cols

    def first_move(self):
        x = random.randint(0, self.rows - 1)
        y = random.randint(0, self.cols - 1)
        return x, y

    def count_adjacent(self, x, y, value):
        count = 0
        for x_range in [-1, 0, 1]:
            for y_range in [-1, 0, 1]:
                sub_x, sub_y = x + x_range, y + y_range
                if self.is_valid(sub_x, sub_y) and self.board[sub_x][sub_y] == value:
                    count += 1
        return count

    def reveal_adjacent(self, x, y):
        for x_range in [-1, 0, 1]:
            for y_range in [-1, 0, 1]:
                sub_x, sub_y = x + x_range, y + y_range
                if self.is_valid(sub_x, sub_y) and self.board[sub_x][sub_y] == '#':
                    self.game.reveal(sub_x, sub_y)

    def flag_adjacent(self, x, y):
        for x_range in [-1, 0, 1]:
            for y_range in [-1, 0, 1]:
                sub_x, sub_y = x + x_range, y + y_range
                if self.is_valid(sub_x, sub_y) and self.board[sub_x][sub_y] == '#':
                    self.game.flag(sub_x, sub_y)

    def simple_solver(self):
        repeat = True
        while repeat:
            repeat = False
            for x in range(self.rows):
                for y in range(self.cols):
                    if not self.board[x][y] in ["0", "F", "#"]:
                        num_flags = self.count_adjacent(x, y, 'F')
                        num_tiles = self.count_adjacent(x, y, '#')
                        hint = int(self.board[x][y])
                        if hint - num_flags == 0:
                            self.reveal_adjacent(x, y)
                            repeat = True
                        elif hint - num_flags == num_tiles:
                            self.flag_adjacent(x, y)
                            repeat = True


    def tank_solve(self):
        pass
    def determine_probability(self):
        pass

    def solve(self):
        # while not self.game.check_win():
            # TODO: use self.board = game.reveal(x, y) to reveal tiles, and self.board = game.flag(x, y) to flag mines.
            self.simple_solver()

def main():
    #rows = int(input("enter number of rows:"))
    #cols = int(input("enter number of cols:"))
    #bombs = int(input("enter number of bombs:"))

#   intermediate board (our goal)
    rows = 16
    cols = 16
    bombs = 40

    game = MinesweeperGameManager(rows, cols, bombs)
    ai = MinesweeperSolver(rows, cols, bombs, game)
    ai.board = game.start_game(ai.first_move())

    ai.solve()

if __name__ == "__main__":
    main()
