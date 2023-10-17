import random
import time

class GameWonException(Exception):
    """
    A Throwable to indicate a successfully solved board
    """
    pass
class GameLossException(Exception):
    """
    A Throwable to indicate a failure to solve a board (we hit a mine...)
    """

    pass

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
        self.board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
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
    def __init__(self, rows, cols, bombs, pause):
        self.rows = rows
        self.cols = cols
        self.bombs = bombs
        self.flagged = 0
        self.pause = pause
        self.step = 0
        self.start_time = 0
        self.__generator__ = MinesweeperGenerator(self.rows, self.cols, self.bombs)
        self.board = [['#' for _ in range(cols)] for _ in range(rows)]

    def is_valid(self, i, j):
        """
        Checks if a coordinate is a valid position on the board.
        """
        return 0 <= i < self.rows and 0 <= j < self.cols

    def start_game(self, first_move):
        """
        Starts the game by calling the generator to generate the board, makes the first move and prints.
        :param first_move: a tuple of the first move's x, y.
        :return: the revealed board after the first move.
        """
        self.board = [['#' for _ in range(self.cols)] for _ in range(self.rows)]
        print("rows: "+str(self.rows))
        print("cols: "+str(self.cols))
        print("bombs: "+str(self.bombs))
        x, y = first_move
        print("AI's first_move: "+str(x)+", "+str(y))
        self.__generator__.generate_board(first_move)
        print("Generated Board:")
        self.__generator__.print_board()

        print("Press Enter to Start")

        input()
        self.start_time = time.time()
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
            print("Duration (seconds): " + str(time.time() - self.start_time - self.pause * self.step))
            raise GameLossException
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
        print("Number of steps: "+ str(self.step))
        print("Duration (seconds): "+str(time.time() - self.start_time - self.pause*self.step))
        raise GameWonException

    def flag(self, x, y):
        """
        Flags a tile as a mine if it's unrevealed.
        """
        if self.is_valid(x, y) and self.board[x][y] == "#":
            self.board[x][y] = "F"
            self.step += 1
            self.flagged += 1
            self.check_win()
            self.print_board()
            return self.board
        else:
            print("invalid move!")

    def unflag(self, x, y):
        """
        Unflags a tile if it's flagged. Not used by AI really.
        """
        if self.is_valid(x, y) and self.board[x][y] == "F":
            self.board[x][y] = "#"
            self.check_win()
            self.flagged -= 1
            self.step += 1
            self.print_board()
            return self.board
        else:
            print("invalid move!")


    def reveal(self, x, y):
        """
        attempts to reveal a unrevealed tile if it's a valid position.
        """
        if self.is_valid(x, y) and self.board[x][y] == "#":
            self.update_board(x, y)
            self.check_win()
            self.step += 1
            self.print_board()
            return self.board
        else:
            print("invalid move!")

    def print_board(self):
        """
        prints the board.
        """
        print("\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\nStep: "+ str(self.step))
        print("Flagged: "+str(self.flagged))
        for row in self.board:
            print(' '.join([str(cell) for cell in row]))
        time.sleep(self.pause)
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

    def count_adjacent(self, x, y, value):
        """
        count the adjacent number of occurrences of the given value around the x, y position.
        :return: (int) the number of occurrences.
        """
        count = 0
        for x_range in [-1, 0, 1]:
            for y_range in [-1, 0, 1]:
                sub_x, sub_y = x + x_range, y + y_range
                if self.is_valid(sub_x, sub_y) and self.board[sub_x][sub_y] == value:
                    count += 1
        return count

    def reveal_adjacent(self, x, y):
        """
        reveals all adjacent tiles of a given position if they are unrevealed.
        """
        revealed = False
        for x_range in [-1, 0, 1]:
            for y_range in [-1, 0, 1]:
                sub_x, sub_y = x + x_range, y + y_range
                if self.is_valid(sub_x, sub_y) and self.board[sub_x][sub_y] == '#':
                    self.game.reveal(sub_x, sub_y)
                    revealed = True
        return revealed

    def flag_adjacent(self, x, y):
        """
        flags all adjacent tiles of a given position if they are unrevealed.
        """
        flagged = False
        for x_range in [-1, 0, 1]:
            for y_range in [-1, 0, 1]:
                sub_x, sub_y = x + x_range, y + y_range
                if self.is_valid(sub_x, sub_y) and self.board[sub_x][sub_y] == '#':
                    self.game.flag(sub_x, sub_y)
                    flag = True
        return flagged

    def simple_solver(self):
        """
        Runs the simple solving algorithm until no more moves can be made.
        """
        repeat = True
        while repeat and not self.game.check_win():
            repeat = False
            for x in range(self.rows):
                for y in range(self.cols):
                    if not self.board[x][y] in ["0", "F", "#"]:
                        num_flags = self.count_adjacent(x, y, 'F')
                        num_tiles = self.count_adjacent(x, y, '#')
                        hint = int(self.board[x][y])
                        if hint - num_flags == 0:
                            repeat = self.reveal_adjacent(x, y)
                        elif hint - num_flags == num_tiles:
                            flagged = self.flag_adjacent(x, y)
                            if repeat == False and flagged == True:
                                repeat = True


    def tank_solve(self):
        pass

    def determine_probability(self):
        pass

    def solve(self):
        """
        Attempts to solve the board using the various techniques until the board is complete.
        """
        self.flags = []
        self.flag_count = 0
        while not self.game.check_win():
            self.simple_solver()

            #place holder to make the simple solver fail if it's stumped
            for x in range(self.rows):
                for y in range(self.cols):
                    if self.board[x][y] == "#":
                        self.game.reveal(x, y)
                        break

def main():
    print("███╗   ███╗██╗███╗   ██╗███████╗███████╗██╗    ██╗███████╗███████╗██████╗ ███████╗██████╗ ")
    time.sleep(0.1)
    print("████╗ ████║██║████╗  ██║██╔════╝██╔════╝██║    ██║██╔════╝██╔════╝██╔══██╗██╔════╝██╔══██╗")
    time.sleep(0.1)
    print("██╔████╔██║██║██╔██╗ ██║█████╗  ███████╗██║ █╗ ██║█████╗  █████╗  ██████╔╝█████╗  ██████╔╝")
    time.sleep(0.1)
    print("██║╚██╔╝██║██║██║╚██╗██║██╔══╝  ╚════██║██║███╗██║██╔══╝  ██╔══╝  ██╔═══╝ ██╔══╝  ██╔══██╗")
    time.sleep(0.1)
    print("██║ ╚═╝ ██║██║██║ ╚████║███████╗███████║╚███╔███╔╝███████╗███████╗██║     ███████╗██║  ██║")
    time.sleep(0.1)
    print("╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝╚══════╝╚══════╝ ╚══╝╚══╝ ╚══════╝╚══════╝╚═╝     ╚══════╝╚═╝  ╚═╝")
    time.sleep(1)

    # uncomment to set the number of rows, columns, and bombs.
    rows = input("enter number of rows:")
    cols = input("enter number of cols:")
    bombs = input("enter number of bombs:")
    pause = input("enter the pause time:")
    games = input("enter the number of games to play:")
    #   intermediate board (our goal)
    try:
        rows = int(rows)
        cols = int(cols)
        bombs = int(bombs)
        pause = float(pause)
        games = int(games)

    except ValueError:
        print("invalid values! Using intermediate configuration (16x16, 40 mines, no pause, 4 games)...")
        rows = 16
        cols = 16
        bombs = 40
        pause = 0
        games = 4

    win = 0
    loss = 0

    game = MinesweeperGameManager(rows, cols, bombs, pause)
    ai = MinesweeperSolver(rows, cols, bombs, game)

    while win + loss < games:
        try:
            ai.board = game.start_game(ai.first_move())
            ai.solve()
        except GameWonException:
            print("\n--- New Game ---")
            win += 1
        except GameLossException:
            print("\n--- New Game ---")
            loss += 1

    print("Wins: " + str(win))
    print("Losses: " + str(loss))
    print("Ratio: " + str(win/(win+loss)))

if __name__ == "__main__":
    main()
