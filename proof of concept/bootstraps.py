import random

# Function to create the game board with mines and numbers
def create_board(size, mines):
    board = [[0] * size for _ in range(size)]

    # Place mines randomly on the board
    for _ in range(mines):
        x, y = random.randint(0, size - 1), random.randint(0, size - 1)
        while board[y][x] == -1:
            x, y = random.randint(0, size - 1), random.randint(0, size - 1)
        board[y][x] = -1

        # Update neighboring cells to indicate the presence of mines
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                nx, ny = x + dx, y + dy
                if 0 <= nx < size and 0 <= ny < size and board[ny][nx] != -1:
                    board[ny][nx] += 1

    return board

# Function to reveal cells on the board
def reveal(board, x, y, revealed):
    size = len(board)
    if not (0 <= x < size and 0 <= y < size) or board[y][x] < 0:
        return
    stack = [(x, y)]
    while stack:
        x, y = stack.pop()
        revealed.add((x, y))
        if board[y][x] == 0:
            for dx in range(-1, 2):
                for dy in range(-1, 2):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < size and 0 <= ny < size and (nx, ny) not in revealed:
                        stack.append((nx, ny))

# Function to print the game board
def print_board(board, revealed, flagged):
    for y in range(len(board)):
        for x in range(len(board[0])):
            if (x, y) in flagged:
                print('F', end=' ')
            elif (x, y) in revealed:
                if board[y][x] == -1:
                    print('X', end=' ')
                else:
                    print(board[y][x], end=' ')
            else:
                print('#', end=' ')
        print()

# Function to solve the Minesweeper game using an AI approach
def ai_solve(board, num_mines):
    size = len(board)
    revealed = set()
    flagged = set()
    while len(revealed) < size * size - num_mines:
        min_prob = float('inf')
        best_cell = None

        # Evaluate probabilities for each cell
        for y in range(size):
            for x in range(size):
                if (x, y) in revealed or (x, y) in flagged:
                    continue
                mines, total = 0, 0
                for dx in range(-1, 2):
                    for dy in range(-1, 2):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < size and 0 <= ny < size:
                            total += 1
                            if (nx, ny) in flagged:
                                mines += 1
                if (x, y) not in flagged:
                    prob = mines / total if total != 0 else 0
                    if prob < min_prob:
                        min_prob = prob
                        best_cell = (x, y)

        if best_cell is None:
            return False, revealed, flagged
        x, y = best_cell
        if board[y][x] == -1:
            flagged.add((x, y))
        else:
            reveal(board, x, y, revealed)
        print_board(board, revealed, flagged)
        print()

    return True, revealed, flagged

# Main function to run the Minesweeper solver
def main():
    size = 16
    mines = 40
    board = create_board(size, mines)

    print("Generated Board:")
    for y in range(len(board)):
        for x in range(len(board[0])):
            if board[y][x] == -1:
                print('X', end=' ')
            else:
                print(board[y][x], end=' ')
        print()
    print("Solving...")
    solved, revealed, flagged = ai_solve(board, mines)
    print("Final Board:")
    print_board(board, revealed, flagged)
    print()
    if solved:
        print("Success!")
    else:
        print("FAILURE")

if __name__ == "__main__":
    main()
