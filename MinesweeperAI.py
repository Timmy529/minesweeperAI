import json
import random
import time
from collections import Counter
from copy import deepcopy

import matplotlib.pyplot as plt

data_collect = True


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


class Region:
    """
    A discrete region of the board.
    """

    def __init__(self, tiles: list[tuple[int, int]], hints: list[tuple[int, int]]) -> None:
        self.tiles = tiles
        """The tile of this region."""

        self.hints = hints
        """The hints of this region."""

        self.amount_of_boards: int = None
        """The amount of possible boards that can exist around this region."""

        self.mine_counts: dict[tuple[int, int], int] = {}
        """The mine counts of each tile in tiles."""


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
        self.runtime = 0
        self.unrevealed = rows * cols
        self.generator = MinesweeperGenerator(self.rows, self.cols, self.bombs)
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
        self.step = 0
        self.flagged = 0
        print("rows: " + str(self.rows))
        print("cols: " + str(self.cols))
        print("bombs: " + str(self.bombs))
        x, y = first_move
        print("AI's first_move: " + str(x) + ", " + str(y))
        self.generator.generate_board(first_move)
        print("Generated Board:")
        self.generator.print_board()

        if self.pause != 0:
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
        tile = self.generator.board[x][y]
        self.board[x][y] = tile
        if tile == 'X':
            for x in range(self.rows):
                for y in range(self.cols):
                    if self.board[x][y] == '#':
                        self.unrevealed += 1
            print("Final Board:")
            self.print_board()
            print("Failed!")
            self.runtime = time.time() - self.start_time - (self.pause * self.step)
            print("Duration (seconds): " + str(self.runtime))
            raise GameLossException
        elif tile == '0':
            for adj_x in [-1, 0, 1]:
                for adj_y in [-1, 0, 1]:
                    if self.is_valid(x + adj_x, y + adj_y) and self.board[x + adj_x][y + adj_y] == '#':
                        self.update_board(x + adj_x, y + adj_y)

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
                if self.board[x][y] == 'F' and self.generator.board[x][y] != 'X':
                    return False
                if self.generator.board[x][y] == 'X' and self.board[x][y] != 'F':
                    return False
        self.print_board()
        print("Success!")
        print("Number of steps: " + str(self.step))
        self.runtime = time.time() - self.start_time - (self.pause * self.step)
        print("Duration (seconds): " + str(self.runtime))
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
            if self.generator.board[x][y] != "X":
                raise GameLossException("flagged non mine!!")
            return self.board
        else:
            print("invalid flag attempt!")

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
            print("invalid unflag attempt!")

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
            print("invalid reveal attempt!")

    def print_board(self):
        """
        prints the board.
        """
        print("\n\n\n")
        for row in self.board:
            print(' '.join([str(cell) for cell in row]))
        print("Step: " + str(self.step))
        print("Flagged: " + str(self.flagged))
        time.sleep(self.pause)


class MinesweeperSolver:
    """
    The AI Solver.
    """

    def __init__(self, rows: int, cols: int, bombs: int, game: MinesweeperGameManager):
        self.rows = rows
        self.cols = cols
        self.bombs = bombs
        self.game = game
        self.flags = []
        self.board = [['#' for col in range(cols)] for row in range(rows)]

        # list to store tank solutions (it's gross, this should be done recursively)
        self.tank_possible_boards = []

    def get_flag_count(self):
        """Returns the number of flags.

        :return: the number of flags
        """
        flags = 0
        for x in range(self.rows):
            for y in range(self.cols):
                if self.board[x][y] == "F":
                    flags += 1
        return flags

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

    def count_adjacent_board(self, x, y, value, board):
        """
        count the adjacent number of occurrences of the given value around the x, y position for a particular board.
        :return: (int) the number of occurrences.
        """
        count = 0
        for x_range in [-1, 0, 1]:
            for y_range in [-1, 0, 1]:
                sub_x, sub_y = x + x_range, y + y_range
                if self.is_valid(sub_x, sub_y) and board[sub_x][sub_y] == value:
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

    def get_num_tiles(self):
        tiles = 0
        for x in range(self.rows):
            for y in range(self.cols):
                if self.board[x][y] == "#":
                    tiles += 1
        return tiles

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
                            repeat = self.flag_adjacent(x, y)
        if self.get_flag_count() == self.bombs:
            for x in range(self.rows):
                for y in range(self.cols):
                    if self.board[x][y] == "#":
                        self.game.reveal(x, y)
        elif self.get_num_tiles() == (self.bombs - self.get_flag_count()):
            for x in range(self.rows):
                for y in range(self.cols):
                    if self.board[x][y] == "#":
                        self.game.flag(x, y)

    def get_border_regions(self) -> list[Region]:
        """
        Gets the discrete regions of the board for tank solving.

        :return: a list of border tile regions
        """
        regions: list[Region] = []
        for x in range(0, self.rows):
            for y in range(0, self.cols):
                if self.board[x][y] == "#":
                    border_hints: list[tuple[int, int]] = self.get_border_hints(x, y)
                    # if we hit any hints, we know this is a border tile
                    if border_hints:
                        self.add_tile_to_region((x, y), regions, border_hints)

        # merge regions (todo this is bad and is probably a source of slowness)
        for region in regions:
            for compare in regions:
                if region == compare:
                    continue
                if self.contains_any(region.hints, compare.hints):
                    region.tiles.extend(compare.tiles)
                    region.hints.extend(compare.hints)
                    regions.remove(compare)
        return regions

    def add_tile_to_region(self,
                           tile: tuple[int, int],
                           regions: list[Region],
                           tile_hints: list[tuple[int, int]]
                           ):
        """
        Adds a tile to the region it belongs in.

        :param tile: the tile to add to a region
        :param regions: the regions identified
        :param tile_hints: the hints surrounding tile
        """
        for region in regions:
            # if a region already has one of the hints from tile, add it to the region
            if self.contains_any(tile_hints, region.hints):
                region.tiles.append(tile)
                region.hints.extend(tile_hints)
                return
        # otherwise create new region
        regions.append(Region([tile], tile_hints))

    def contains_any(self, list_a: list, list_b: list) -> bool:
        """
        Checks if list_a contains any element in list_b, vice versa.

        :param list_a: the first list
        :param list_b: the second list
        :return: true if list_a contains any element in list_b or vice versa, false else
        """
        return any(i in list_a for i in list_b)

    def contains_all(self, element, list: list):
        """Checks if list contains only element, any number of times.

        :param element: the element to look for
        :param list: the list to look in
        """
        return all(element == x for x in list)

    def get_border_hints(self, x: int, y: int) -> list[tuple[int, int]]:
        """
        Gets the hint tiles that border a tile with the given coordinates.

        :param x: the x coordinate of the tile
        :param y: the y coordinate of the tile
        :return: all hint tiles that border the given tile
        """
        hints: list[str] = ["0", "1", "2", "3", "4", "5", "6", "7", "8"]
        border_hints: list[tuple[int, int]] = []
        for adj_x in [-1, 0, 1]:
            for adj_y in [-1, 0, 1]:
                if self.is_valid(x + adj_x, y + adj_y) and self.board[x + adj_x][y + adj_y] in hints:
                    border_hints.append((x + adj_x, y + adj_y))
        return border_hints

    def get_border_tiles(self, x: int, y: int, tile_type: str) -> list[tuple[int, int]]:
        """Gets the tiles of type tile_type that border a tile with the given coordinates.

        :param x: the x coordinate of the tile
        :param y: the y coordinate of the tile
        :param tile_type: the tile type to get
        :return: all tiles of type tile_type that border the given tile
        """
        tiles: list[tuple[int, int]] = []
        for adj_x in [-1, 0, 1]:
            for adj_y in [-1, 0, 1]:
                if self.is_valid(x + adj_x, y + adj_y) and self.board[x + adj_x][y + adj_y] == tile_type:
                    tiles.append((x + adj_x, y + adj_y))
        return tiles

    def final_flag_endgame_condition(self, tile, possibilities):
        x, y = tile
        counter = 0
        hint_val: list[str] = ["0", "1", "2", "3", "4", "5", "6", "7", "8"]
        for tile_x in [-1, 0, 1]:
            for tile_y in [-1, 0, 1]:
                x_in_use = x + tile_x
                y_in_use = y + tile_y
                if self.is_valid(x_in_use, y_in_use) and self.board[x_in_use][y_in_use] in hint_val:
                    bombs_around = int(self.board[x + tile_x + second_x][y + tile_y + second_y])
                    flags_around = self.count_adjacent(x_in_use, y_in_use, 'F')
                    if bombs_around > flags_around:
                        for second_x in [-1, 0, 1]:
                            for second_y in [-1, 0, 1]:
                                if self.is_valid(second_x, second_y):
                                    final_x = x_in_use + second_x
                                    final_y = y_in_use + second_y
                                    if self.board[final_x][final_y] == '#':
                                        possibilities.append([final_x, final_y])

    def check_endgame_flag_block_condition(self) -> bool:
        """
        Check if all adjacent tiles are flagged, indicating endgame.

        :return: a bool true if all border tiles are flagged, false otherwise.
        """
        for x in range(self.rows):
            for y in range(self.cols):
                if self.board[x][y] == '#' and self.check_adjacent_flagged((x, y)):
                    return True
        return False

    def check_adjacent_flagged(self, tile) -> bool:
        """
        Check if a tiles adjacent tiles are flagged or unrevealed(used to check endgame condition).

        :return: a bool true if all adjacent tiles is flagged, false otherwise.
        """
        x, y = tile
        for x_box in [-1, 0, 1]:
            for y_box in [-1, 0, 1]:
                num_x, num_y = x + x_box, y + y_box
                if 0 <= num_x < self.rows and 0 <= num_y < self.cols and self.board[num_x][num_y] not in ["#", "F"]:
                    return False
        #print("adjacent flagged true")
        return True

    def tank_solve(self):
        """
        Solves each region of the board with the tank solver.
        """
        # print("WE'RE BRINGING OUT THE TANK.")

        # get the regions of the board
        regions = self.get_border_regions()

        # if the only region contains all flags...
        # TODO this does not work
        # if len(regions) == 1 and self.contains_all("F", regions[0].tiles):
        #     # we gotta guess
        #     self.guess_adjacent_tile(regions[0])
        #     return

        # get the mine counts for every region
        for region in regions:
            region.mine_counts = self.tank_solve_region(region)

        # track if we've altered (revealed or flagged) a tile
        have_altered_tiles: bool = False

        # track the tile with the lowest chance of being a mine
        lowest_mine: tuple[int, int] = ()
        lowest_mine_count: int = 32768
        lowest_mines_list = []

        # open all the 0s
        for region in regions:
            for tile in region.mine_counts:
                tile_x = tile[0]
                tile_y = tile[1]
                # if the tile is always a mine, flag it
                if region.mine_counts[tile] == region.amount_of_boards:
                    self.game.flag(tile_x, tile_y)
                    have_altered_tiles = True
                # if its never a mine, open it
                elif region.mine_counts[tile] == 0:
                    self.game.reveal(tile_x, tile_y)
                    have_altered_tiles = True
                # if it's just a chance, check if it's the lowest we've seen so far
                elif region.mine_counts[tile] < lowest_mine_count:
                    lowest_mine_count = region.mine_counts[tile]
                    lowest_mine = tile
                    lowest_mines_list.append(lowest_mine)
                elif region.mine_counts[tile] == lowest_mine_count:
                    lowest_mines_list.append(tile)

        # this is to account for the endgame condition of having one last flag but multiple possible spots available
        if not have_altered_tiles and self.bombs - self.flag_count == 1:
            list_of_possible = []
            list_of_overlap = []
            for x in range(self.rows):
                for y in range(self.cols):
                    if self.board[x][y] == '#':
                        tile = x, y
                        list_of_possible.append(tile)
            for tile in list_of_possible:
                self.final_flag_endgame_condition(tile, list_of_overlap)
            if list_of_overlap != []:
                counter = Counter(list_of_overlap)
                most_common_tile = counter.most_common(1)[0][0]
                self.game.reveal(most_common_tile[0], most_common_tile[1])
                have_altered_tiles = True

        # this is to account for the possibility of all #s being surrounded by #s & Fs only
        if self.check_endgame_flag_block_condition() and not have_altered_tiles:
            unrevealed_tiles_list = [(x, y) for x in range(self.game.rows) for y in range(self.game.cols) if
                                     self.game.board[x][y] == '#']
            if unrevealed_tiles_list != []:
                # x, y = random.choice(unrevealed_tiles_list)
                # self.game.reveal(x, y)
                # have_altered_tiles = True
                tile_counter = 0
                tile_two_or_more = 0, 0
                for tile in unrevealed_tiles_list:
                    temp_counter = 0
                    for x_box in [-1, 0, 1]:
                        for y_box in [-1, 0, 1]:
                            if self.is_valid(x_box, y_box) and self.board[x_box][y_box] == '#':
                                temp_counter += 1
                    if temp_counter > tile_counter:
                        tile_counter = temp_counter
                        tile_two_or_more = tile
                if tile_two_or_more != (0, 0):
                    self.game.reveal(*tile_two_or_more)
                    have_altered_tiles = True

        # if we didn't open any, open the tile with the lowest chance of being a mine
        # TODO: this is where we should change to pick a better tile
        if not have_altered_tiles and lowest_mine != ():
            self.game.reveal(lowest_mine[0], lowest_mine[1])

    def guess_adjacent_tile(self, region: Region):
        """Guesses an adjacent unopened tile of a region. 
        Should be ran when a region contains only flags and it is the last region.

        :param region: the region
        """
        # the tiles we might open
        possible_tiles: list[tuple[int, int]] = []

        # add every adjacent "#"
        for tile in region.tiles:
            possible_tiles += (x for x in self.get_border_tiles(tile[0], tile[1], "#"))

        # remove duplicates
        possible_tiles = list(set(possible_tiles))

        # get a random tile
        tile_to_open = possible_tiles[random.randint(0, len(possible_tiles))]
        # guess
        self.game.reveal(tile_to_open[0], tile_to_open[1])

    def tank_solve_region(self, region: Region) -> dict[tuple[int, int], int]:
        """
        Solves a region of the board with the tank solver.

        :param region: the undiscovered border tiles of the region to solve
        :return: a dict mapping each border tile in region to the amount of times it appeared as a mine
        """
        # the dictionary that tracks how many times a given tile was flagged
        mine_counts: dict[tuple[int, int], int] = {}

        # initalize dictionary
        for tile in region.tiles:
            mine_counts[tile] = 0

        # clear the list
        self.tank_possible_boards.clear()

        # populate the list
        self.get_possible_boards(region, 0, self.board)

        # count how many times each tile in the region appeared as a flag
        for board in self.tank_possible_boards:
            for tile in mine_counts:
                tile_x = tile[0]
                tile_y = tile[1]
                # if the tile is a mine here, add one
                if board[tile_x][tile_y] == "F":
                    mine_counts[tile] += 1
        return mine_counts

    def get_possible_boards(self,
                            region: Region,
                            depth: int,
                            board: list[list[list[tuple[int, int]]]]
                            ):
        """
        Gets all possible board configurations around a given region.

        For the purpose of this function, a new character 'N' will be used to denote a cell that does *not* contain a mine. (its an anti-flag)
        This is to validate that a state is valid according to the hints around it.

        :param region: the region of unmarked tiles to iterate through
        :param depth: the recursion depth (how deep we are in the list of tiles)
        :param board: the current working board
        """
        # create a new board for both possible states of a tile
        board_flag = deepcopy(board)
        board_antiflag = deepcopy(board)

        # get the tile corresponding to how deep we are
        tile = region.tiles[depth]
        tile_x = tile[0]
        tile_y = tile[1]

        # flag the tile and iterate down
        board_flag[tile_x][tile_y] = "F"
        if self.check_region_is_valid(region.hints, board_flag):
            # if we're done and the board is valid, add it to the board list
            if depth == len(region.tiles) - 1:
                self.tank_possible_boards.append(board_flag)
            # otherwise keep going
            else:
                self.get_possible_boards(region, depth + 1, board_flag)

        # antiflag the tile and iterate down
        board_antiflag[tile_x][tile_y] = "N"
        if self.check_region_is_valid(region.hints, board_antiflag):
            if depth == len(region.tiles) - 1:
                self.tank_possible_boards.append(board_antiflag)
            else:
                self.get_possible_boards(region, depth + 1, board_antiflag)

    def check_region_is_valid(self, hints: list[tuple[int, int]], board: list[list[list[tuple[int, int]]]]) -> bool:
        """
        Given a region (a list of hints in this case) check that all the surrounding tile create a valid configuration.

        :param hints: the hints to check
        :param board: the board to check
        :return: true if the board is valid, false else
        """
        for hint in hints:
            hint_x = hint[0]
            hint_y = hint[1]

            # too many flags
            # flags > hint number
            if self.count_adjacent_board(hint_x, hint_y, "F", board) > int(self.board[hint_x][hint_y]):
                return False

            # too few flags (we have asserted there are too few mines)
            # hint number - flags > number of remaining unmarked spaces (this is why we need the anti-flag)
            if int(self.board[hint_x][hint_y]) - self.count_adjacent_board(hint_x, hint_y, "F",
                                                                           board) > self.count_adjacent_board(hint_x,
                                                                                                              hint_y,
                                                                                                              "#",
                                                                                                              board):
                return False
            # oh my god this formatting is so disgusting im not even going to touch it ^^
        return True

    def solve(self):
        """
        Attempts to solve the board using the various techniques until the board is complete.
        """
        self.flags = []
        self.flag_count = 0
        while not self.game.check_win():
            self.simple_solver()
            self.tank_solve()


def main():
    if not data_collect:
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
                print("\n--- New Game ---")
                ai.board = game.start_game(ai.first_move())
                ai.solve()
            except GameWonException:
                win += 1
            except GameLossException:
                loss += 1

        print("Wins: " + str(win))
        print("Losses: " + str(loss))
        print("Ratio: " + str(win / (win + loss)))
    else:
        basic_configurations = [
            # difficulty based boards
            {
                # 12.34% mine density
                "rows": 9,
                "cols": 9,
                "bombs": 10,
                "pause": 0,
                "games": 10,
            },
            {
                # 13.39% mine density
                "rows": 9,
                "cols": 16,
                "bombs": 20,
                "pause": 0,
                "games": 10,
            },
            {
                # 15.63% mine density
                "rows": 16,
                "cols": 16,
                "bombs": 40,
                "pause": 0,
                "games": 10,
            },
            {
                # 20.63% mine density
                "rows": 16,
                "cols": 30,
                "bombs": 99,
                "pause": 0,
                "games": 10,
            },
            {
                # 25% mine density
                "rows": 30,
                "cols": 30,
                "bombs": 225,
                "pause": 0,
                "games": 10,
            }
        ]
        state_space_configurations = [
            # constant density boards (10% mine density)
            {
                "rows": 10,
                "cols": 10,
                "bombs": 10,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 20,
                "cols": 20,
                "bombs": 40,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 30,
                "cols": 30,
                "bombs": 90,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 40,
                "cols": 40,
                "bombs": 160,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 50,
                "cols": 50,
                "bombs": 250,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 60,
                "cols": 60,
                "bombs": 360,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 70,
                "cols": 70,
                "bombs": 490,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 80,
                "cols": 80,
                "bombs": 640,
                "pause": 0,
                "games": 10,
            },
            # {
            #     "rows": 90,
            #     "cols": 90,
            #     "bombs": 810,
            #     "pause": 0,
            #     "games": 10,
            # },
            # {
            #     "rows": 100,
            #     "cols": 100,
            #     "bombs": 1000,
            #     "pause": 0,
            #     "games": 10,
            # }
        ]
        density_configurations = [
            # mine density test boards (16x16)
            {
                "rows": 10,
                "cols": 10,
                "bombs": 5,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 10,
                "cols": 10,
                "bombs": 10,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 10,
                "cols": 10,
                "bombs": 15,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 10,
                "cols": 10,
                "bombs": 20,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 10,
                "cols": 10,
                "bombs": 25,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 10,
                "cols": 10,
                "bombs": 30,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 10,
                "cols": 10,
                "bombs": 35,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 10,
                "cols": 10,
                "bombs": 40,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 10,
                "cols": 10,
                "bombs": 45,
                "pause": 0,
                "games": 10,
            },
            {
                "rows": 10,
                "cols": 10,
                "bombs": 50,
                "pause": 0,
                "games": 10,
            }
        ]

        game = MinesweeperGameManager(0, 0, 0, 0)
        ai = MinesweeperSolver(0, 0, 0, game)

        # Difficulty Trials

        basic_results = [

        ]

        for config in basic_configurations:
            game.rows = config["rows"]
            game.cols = config["cols"]
            game.bombs = config["bombs"]
            game.generator.rows = config["rows"]
            game.generator.cols = config["cols"]
            game.generator.mines = config["bombs"]
            ai.rows = config["rows"]
            ai.cols = config["cols"]
            ai.bombs = config["bombs"]

            win = 0
            loss = 0
            runtime = []
            unrevealed = []
            flagged = []

            for _ in range(config['games']):
                try:
                    ai.board = game.start_game(ai.first_move())
                    ai.solve()
                except GameWonException:
                    win += 1
                    runtime.append(game.runtime)

                except (GameLossException):
                    loss += 1
                    unrevealed.append(game.unrevealed)
                    flagged.append(game.flagged)
            basic_results.append({
                "rows": config['rows'],
                "cols": config['cols'],
                "bombs": config['bombs'],
                "ratio": win / (win + loss),
                "avg_runtime": sum(runtime) / len(runtime) if len(runtime) > 0 else 0,
                "avg_unrevealed": sum(unrevealed) / len(unrevealed) if len(unrevealed) > 0 else 0,
                "avg_flagged": sum(flagged) / len(flagged) if len(flagged) > 0 else 0
            })

        # Size trials

        state_space_results = [

        ]

        for config in state_space_configurations:
            game.rows = config["rows"]
            game.cols = config["cols"]
            game.bombs = config["bombs"]
            game.generator.rows = config["rows"]
            game.generator.cols = config["cols"]
            game.generator.mines = config["bombs"]
            ai.rows = config["rows"]
            ai.cols = config["cols"]
            ai.bombs = config["bombs"]

            win = 0
            loss = 0
            runtime = []
            unrevealed = []
            flagged = []

            for _ in range(config['games']):
                try:
                    ai.board = game.start_game(ai.first_move())
                    ai.solve()
                except GameWonException:
                    win += 1
                    runtime.append(game.runtime)

                except GameLossException:
                    loss += 1
                    unrevealed.append(game.unrevealed)
                    flagged.append(game.flagged)
            state_space_results.append({
                "rows": config['rows'],
                "cols": config['cols'],
                "bombs": config['bombs'],
                "ratio": win / (win + loss),
                "avg_runtime": sum(runtime) / len(runtime) if len(runtime) > 0 else 0,
                "avg_unrevealed": sum(unrevealed) / len(unrevealed) if len(unrevealed) > 0 else 0,
                "avg_flagged": sum(flagged) / len(flagged) if len(flagged) > 0 else 0
            })

        # Density trials

        density_results = [

        ]

        for config in density_configurations:
            game.rows = config["rows"]
            game.cols = config["cols"]
            game.bombs = config["bombs"]
            game.generator.rows = config["rows"]
            game.generator.cols = config["cols"]
            game.generator.mines = config["bombs"]
            ai.rows = config["rows"]
            ai.cols = config["cols"]
            ai.bombs = config["bombs"]

            win = 0
            loss = 0
            runtime = []
            unrevealed = []
            flagged = []

            for _ in range(config['games']):
                try:
                    ai.board = game.start_game(ai.first_move())
                    ai.solve()
                except GameWonException:
                    win += 1
                    runtime.append(game.runtime)

                except GameLossException:
                    loss += 1
                    unrevealed.append(game.unrevealed)
                    flagged.append(game.flagged)
            density_results.append({
                "rows": config['rows'],
                "cols": config['cols'],
                "bombs": config['bombs'],
                "ratio": win / (win + loss),
                "avg_runtime": sum(runtime) / len(runtime) if len(runtime) > 0 else 0,
                "avg_unrevealed": sum(unrevealed) / len(unrevealed) if len(unrevealed) > 0 else 0,
                "avg_flagged": sum(flagged) / len(flagged) if len(flagged) > 0 else 0
            })

        # Stats on Difficulty

        basic_ratio_points = []
        basic_runtime_points = []
        basic_unrevealed_points = []
        basic_flagged_points = []
        for num in range(len(basic_results)):
            basic_ratio_points.append((basic_results[num]['ratio'] * 100, num))
            basic_runtime_points.append((basic_results[num]['avg_runtime'], num))
            unrevealed_percent = (basic_results[num]['avg_unrevealed'] * 100) / (
                    basic_results[num]['rows'] * basic_results[num]['cols'])
            basic_unrevealed_points.append((unrevealed_percent, num))
            flagged_percent = (basic_results[num]['avg_flagged'] * 100) / basic_results[num]['bombs']
            basic_flagged_points.append((flagged_percent, num))

        # Separate the x and y coordinates
        x1, y1 = zip(*basic_ratio_points)
        x2, y2 = zip(*basic_runtime_points)
        x3, y3 = zip(*basic_unrevealed_points)
        x4, y4 = zip(*basic_flagged_points)

        # Create a line plot
        plt.plot(y1, x1, label='', color='blue')
        # Add labels and title
        plt.ylabel('Win/Loss %')
        plt.xlabel('Difficulty')
        plt.title('Difficulty & Win/Loss Ratio')

        # Display the plot
        plt.legend()
        plt.show()
        plt.clf()

        # Create a line plot
        plt.plot(y2, x2, label='', color='red')
        # Add labels and title
        plt.ylabel('Runtime(seconds)')
        plt.xlabel('Difficulty')
        plt.title('Difficulty & Runtime')

        # Display the plot
        plt.legend()
        plt.show()
        plt.clf()

        # Create a line plot
        plt.plot(y3, x3, label='% unrevealed', color='blue')
        plt.plot(y4, x4, label='% flagged', color='red')

        # Add labels and title
        plt.ylabel('Progress %')
        plt.xlabel('Difficulty')
        plt.title('Difficulty & Progress')

        # Display the plot
        plt.legend()
        plt.show()
        plt.clf()

        # Stats on Size

        state_space_ratio_points = []
        state_space_runtime_points = []
        state_space_unrevealed_points = []
        state_space_flagged_points = []
        for result in state_space_results:
            state_space_ratio_points.append((result['ratio'] * 100, result['rows'] * result['cols']))
            state_space_runtime_points.append((result['avg_runtime'], result['rows'] * result['cols']))
            unrevealed_percent = (result['avg_unrevealed'] * 100) / (result['rows'] * result['cols'])
            state_space_unrevealed_points.append((unrevealed_percent, result['rows'] * result['cols']))
            flagged_percent = (result['avg_flagged'] * 100) / result['bombs']
            state_space_flagged_points.append((flagged_percent, result['rows'] * result['cols']))

        # Separate the x and y coordinates
        x1, y1 = zip(*state_space_ratio_points)
        x2, y2 = zip(*state_space_runtime_points)
        x3, y3 = zip(*state_space_unrevealed_points)
        x4, y4 = zip(*state_space_flagged_points)

        # Create a line plot
        plt.plot(y1, x1, label='', color='blue')
        # Add labels and title
        plt.ylabel('Win/Loss %')
        plt.xlabel('Number of Tiles')
        plt.title('Size & Win/Loss Ratio')

        # Display the plot
        plt.legend()
        plt.show()
        plt.clf()

        # Create a line plot
        plt.plot(y2, x2, label='', color='red')
        # Add labels and title
        plt.ylabel('Runtime(seconds)')
        plt.xlabel('Number of Tiles')
        plt.title('Size & Runtime')

        # Display the plot
        plt.legend()
        plt.show()
        plt.clf()

        # Create a line plot
        plt.plot(y3, x3, label='% unrevealed', color='blue')
        plt.plot(y4, x4, label='% flagged', color='red')

        # Add labels and title
        plt.ylabel('Progress %')
        plt.xlabel('Number of Tiles')
        plt.title('Size & Progress')

        # Display the plot
        plt.legend()
        plt.show()
        plt.clf()

        # Stats on Density

        density_ratio_points = []
        density_runtime_points = []
        density_unrevealed_points = []
        density_flagged_points = []
        for result in density_results:
            density = result['bombs'] * 100 / (result['rows'] * result['cols'])
            density_ratio_points.append((result['ratio'] * 100, density))
            density_runtime_points.append((result['avg_runtime'], density))
            unrevealed_percent = (result['avg_unrevealed'] * 100) / (result['rows'] * result['cols'])
            density_unrevealed_points.append((unrevealed_percent, density))
            flagged_percent = (result['avg_flagged'] * 100) / result['bombs']
            density_flagged_points.append((flagged_percent, density))

        # Separate the x and y coordinates
        x1, y1 = zip(*density_ratio_points)
        x2, y2 = zip(*density_runtime_points)
        x3, y3 = zip(*density_unrevealed_points)
        x4, y4 = zip(*density_flagged_points)

        # Create a line plot
        plt.plot(y1, x1, label='', color='blue')
        # Add labels and title
        plt.ylabel('Win/Loss %')
        plt.xlabel('Density %')
        plt.title('Density & Win/Loss Ratio')

        # Display the plot
        plt.legend()
        plt.show()
        plt.clf()

        # Create a line plot
        plt.plot(y2, x2, label='', color='red')
        # Add labels and title
        plt.ylabel('Runtime(seconds)')
        plt.xlabel('Density %')
        plt.title('Density & Runtime')

        # Display the plot
        plt.legend()
        plt.show()
        plt.clf()

        # Create a line plot
        plt.plot(y3, x3, label='% unrevealed', color='blue')
        plt.plot(y4, x4, label='% flagged', color='red')

        # Add labels and title
        plt.ylabel('Progress %')
        plt.xlabel('Density %')
        plt.title('Density & Progress')

        # Display the plot
        plt.legend()
        plt.show()
        plt.clf()

        with open("results.json", "w") as json_file:
            json.dump(basic_results, json_file, indent=4)
            json.dump(state_space_results, json_file, indent=4)
            json.dump(density_results, json_file, indent=4)


if __name__ == "__main__":
    main()
