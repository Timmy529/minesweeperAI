import random
from collections import defaultdict


class MinesweeperGenerator:
    """
    The Class for the Minesweeper Board Generator.
    Separated to ensure compartmentalization of the generated board from the AI.
    Also nice for organization.
    """
    def __init__(self, rows, cols, mines):
        self.rows = rows
        self.cols = cols
        self.mines = mines
        # only the generator and the game manager should access this directly!
        self.board = [[0 for _ in range(cols)] for _ in range(rows)]

    def is_valid(self, x, y):
        """
        Checks if a coordinate is a valid position on the board.
        """
        return 0 <= x < self.rows and 0 <= y < self.cols

    def place_mines(self, start_pos):
        """
        Places mines on the empty board until the number of placed mines equals `self.mines`
        :param start_pos: a tuple of the x, y starting position to ensure a viable start.
        """
        num_mines_placed = 0
        while num_mines_placed < self.mines:
            mine_position = (random.randint(0, self.rows - 1), random.randint(0, self.cols - 1))
            x, y = mine_position
            if self.board[x][y] != 'X' and not self.is_near_start(start_pos, mine_position):
                self.board[x][y] = 'X'  # Mark as a mine
                num_mines_placed += 1

    def is_near_start(self, start_pos, mine_position):
        """
        Checks if a new potential mine position is near the starting position.
        :param start_pos: a tuple of the x, y starting position to ensure a viable start.
        :param mine_position: a tuple of the x, y mine position.
        :return: boolean whether the position is valid
        """
        i, j = start_pos
        x, y = mine_position
        return abs(x - i) <= 1 and abs(y - j) <= 1

    def count_mines_around(self, i, j):
        """
        Counts the number of mines around a tile.
        :return: (int) the number of mines around the tile
        """
        count = 0
        for x in [-1, 0, 1]:
            for y in [-1, 0, 1]:
                ni, nj = i + x, j + y
                if self.is_valid(ni, nj) and self.board[ni][nj] == 'X':
                    count += 1
        return count

    def generate_board(self, start_pos):
        """
        Generates the board based on the size set by `self.rows` and `self.columns` and the number of mines set by `self.bombs`
        :param start_pos: a tuple of the first move's x, y position.
        """
        self.place_mines(start_pos)
        for i in range(self.rows):
            for j in range(self.cols):
                if self.board[i][j] != 'X':
                    self.board[i][j] = str(self.count_mines_around(i, j))

    def print_board(self):
        """
        prints the board.
        """
        for row in self.board:
            print(' '.join([str(cell) for cell in row]))

class MinesweeperGameManager:
    """
    The Game manager that is responsible for maintaining the completed board progress,
    revealing tiles from the generated board, flagging tiles,
    checking win conditions, and checking fail conditions.
    """
    def __init__(self, rows, cols, bombs):
        self.rows = rows
        self.cols = cols
        self.bombs = bombs
        self.__generator__ = MinesweeperGenerator(self.rows, self.cols, self.bombs)
        self.board = [['#' for _ in range(cols)] for _ in range(rows)]

    def is_valid(self, i, j):
        """
        Checks if a coordinate is a valid position on the board.
        """
        return 0 <= i < self.rows and 0 <= j < self.cols

    def start_game(self, first_move):
        """
        Starts the game by calling the generator to generate the board, makes the first move and prints .
        :param first_move: a tuple of the first move's x, y.
        :return: the revealed board after the first move.
        """
        self.__generator__.generate_board(first_move)
        print("Generated Board:")
        self.__generator__.print_board()
        x, y = first_move
        print("first_move: "+str(x)+", "+str(y))
        self.reveal(x, y)
        return self.board

    def update_board(self, x, y):
        """
        Checks if the revealed tile is a mine, and ends with a FAILURE.
        Also checks if the revealed tile is a 0 and reveals adjacent tiles.
        """
        tile = self.__generator__.board[x][y]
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
        """
        Checks the win conditions:
        1. are there any unrevealed tiles?
        2. Are there any flags that aren't bombs?
        3. Are there any bombs that aren't flagged?
        :return: False if any of these are true. Ends with success otherwise.
        """
        for x in range(self.rows):
            for y in range(self.cols):
                if self.board[x][y] == '#':
                    return False
        for x in range(self.rows):
            for y in range(self.cols):
                if self.board[x][y] == 'F' and self.__generator__.board[x][y] != 'X':
                    return False
                if self.__generator__.board[x][y] == 'X' and self.board[x][y] != 'F':
                    return False

        print("Success!")
        exit()

    def flag(self, x, y):
        """
        Flags a tile as a mine if it's unrevealed.
        """
        if self.is_valid(x, y) and self.board[x][y] == "#":
            self.board[x][y] = "F"
            self.print_board()
            print()
            self.check_win()
            return self.board
        else:
            print("invalid move!")

    def unflag(self, x, y):
        """
        Unflags a tile if it's flagged. Not used by AI really.
        """
        if self.is_valid(x, y) and self.board[x][y] == "F":
            self.board[x][y] = "#"
            self.print_board()
            print()
            self.check_win()
            return self.board
        else:
            print("invalid move!")


    def reveal(self, x, y):
        """
        attempts to reveal a unrevealed tile if it's a valid position.
        """
        if self.is_valid(x, y) and self.board[x][y] == "#":
            self.update_board(x, y)
            self.print_board()
            print()
            self.check_win()
            return self.board
        else:
            print("invalid move!")

    def print_board(self):
        """
        prints the board.
        """
        for row in self.board:
            print(' '.join([str(cell) for cell in row]))

class MinesweeperSolver:
    """
    The AI Solver.
    """
    def __init__(self, rows, cols, bombs, game):
        self.rows = rows
        self.cols = cols
        self.bombs = bombs
        self.flag_count = 0
        self.game = game
        self.flags = []
        self.board = [['#' for col in range(cols)] for row in range(rows)]

    def is_valid(self, i, j):
        """
        Checks if a coordinate is a valid position on the board.
        """
        return 0 <= i < self.rows and 0 <= j < self.cols

    def first_move(self):
        """
        randomly chooses a first move.
        :return: a tuple of the x, y position
        """
        x = random.randint(0, self.rows - 1)
        y = random.randint(0, self.cols - 1)
        return x, y

    def count_adjacent(self, x, y, symbol, board=None):
        """
        count the adjacent number of occurrences of the given value around the x, y position.
        :return: (int) the number of occurrences.
        """
        if board is None:
            board = self.board  # Use the main board if none is provided
        count = 0
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if 0 <= x + dx < self.rows and 0 <= y + dy < self.cols and board[x + dx][y + dy] == symbol:
                    count += 1
        return count

    def reveal_adjacent(self, x, y):
        """
        reveals all adjacent tiles of a given position if they are unrevealed.
        """
        for x_range in [-1, 0, 1]:
            for y_range in [-1, 0, 1]:
                sub_x, sub_y = x + x_range, y + y_range
                if self.is_valid(sub_x, sub_y) and self.board[sub_x][sub_y] == '#':
                    self.game.reveal(sub_x, sub_y)

    def flag_adjacent(self, x, y):
        """
        flags all adjacent tiles of a given position if they are unrevealed.
        """
        for x_range in [-1, 0, 1]:
            for y_range in [-1, 0, 1]:
                sub_x, sub_y = x + x_range, y + y_range
                if self.is_valid(sub_x, sub_y) and self.board[sub_x][sub_y] == '#':
                    self.game.flag(sub_x, sub_y)
                    self.flag_count += 1

    def simple_solver(self):
        """
        Runs the simple solving algorithm until no more moves can be made.
        """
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
                        else:
                            self.tank_solve(x, y)

    def determine_validity(self, config):
        temp_board = [row[:] for row in self.board]  # Create a deep copy of the board
        for tile, state in config:
            if state == "mine":
                x, y = tile
                temp_board[x][y] = "X"  # Mark as mine

        for tile, _ in config:
            x, y = tile
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    if 0 <= x + dx < self.rows and 0 <= y + dy < self.cols and temp_board[x + dx][y + dy].isdigit():
                        num = int(temp_board[x + dx][y + dy])
                        num_mines = self.count_adjacent(x + dx, y + dy, "X", temp_board)  # Count mines on temp_board
                        if num != num_mines:
                            return False
        return True

    def generate_combinations(self, tiles):
        """
        Generate all possible configurations of mines for the given tiles.

        :param tiles: List of tile coordinates.
        :return: List of configurations, where each configuration is a list of tuples containing tile coordinates and their state ("mine" or "no mine").
        """
        if not tiles:  # Base case: if no tiles left, return an empty configuration
            return [[]]

        first_tile = tiles[0]
        remaining_tiles = tiles[1:]

        # Recursive call for the remaining tiles
        combinations_without_first = self.generate_combinations(remaining_tiles)

        # Combinations where the first tile has a mine
        with_mine = [[(first_tile, "mine")] + combo for combo in combinations_without_first]

        # Combinations where the first tile doesn't have a mine
        without_mine = [[(first_tile, "no mine")] + combo for combo in combinations_without_first]

        return with_mine + without_mine

    def tank_solve(self, stuck_x, stuck_y, vic=4):
        """
        1) Identify hidden tiles in vicinity.
        2) Generate all possible configurations for vicinity.
        3) Filter out invalid configurations based on the current board state.
        4) Count occurrences of mines for each tile across valid configurations, flag highest
        5) If tied, work in Alaina's probability equation
        """
        border_tiles = []  # A list to store coordinates of border tiles
        unknown_tiles = []  # Tiles that are hidden and not flagged
        half_vic = vic // 2

        # Identify border and unknown tiles
        for x in range(max(0, stuck_x - half_vic), min(self.rows, stuck_x + half_vic + 1)):
            for y in range(max(0, stuck_y - half_vic), min(self.cols, stuck_y + half_vic + 1)):
                if not self.board[x][y] in ["0", "F", "#"]:
                    num_hidden = self.count_adjacent(x, y, '#')
                    if num_hidden > 0:
                        border_tiles.append((x, y))
                elif self.board[x][y] == "#":
                    unknown_tiles.append((x, y))

        # Generate all possible configurations for unknown tiles
        all_combinations = self.generate_combinations(unknown_tiles)

        # Filter out invalid configurations based on known information
        valid_combinations = [combo for combo in all_combinations if self.determine_validity(combo)]

        # Count mine occurances for each
        bomb_counts = defaultdict(int)
        for combo in valid_combinations:
            for tile, state in combo:
                if state == "mine":
                    bomb_counts[tile] += 1

        # Determine the tile that's most likely to be a bomb
        if bomb_counts:
            # Get all tiles with this max count
            most_likely_bombs = [tile for tile, count in bomb_counts.items() if count == max_count]

            # Initialize variables to keep track of the tile with the highest probability
            max_prob = -1  # no possible way for this to be greater than prob, gets replaced immediately in loop
            chosen_tile = None

            # Iterate over the most likely bombs
            for tile in most_likely_bombs:
                # Compute the probability for the current tile
                current_prob = self.determine_probability(tile)

                # Update max_prob and chosen_tile if the current tile's probability is greater
                if current_prob > max_prob:
                    max_prob = current_prob
                    chosen_tile = tile

            # Flag the chosen tile
            x, y = chosen_tile
            self.board[x][y] = "F"
        else:
            pass



    def determine_probability(self, tile):
        """
        prob_based_bomb = self.flag_count / self.bombs
        prob_B = .00
        pe
        """


    def solve(self):
        """
        Attempts to solve the board using the various techniques until the board is complete.
        """
        while not self.game.check_win():
            self.simple_solver()

def main():
    # uncomment to set the number of rows, columns, and bombs.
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
