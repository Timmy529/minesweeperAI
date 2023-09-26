import random

def create_board(size, mines):
    board = [[0] * size for _ in range(size)]
    for _ in range(mines):
        x, y = random.randint(0, size - 1), random.randint(0, size - 1)
        while board[y][x] == -1:
            x, y = random.randint(0, size - 1), random.randint(0, size - 1)
        board[y][x] = -1
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                nx, ny = x + dx, y + dy
                if 0 <= nx < size and 0 <= ny < size and board[ny][nx] != -1:
                    board[ny][nx] += 1
    return board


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


def print_board(board, revealed, flagged):
    for y in range(len(board)):
        for x in range(len(board[0])):
            if (x, y) in flagged:
                print('F', end=' ')
            elif (x, y) in revealed:
                if board[y][x] == -1:
                    print('B', end=' ')
                else:
                    print(board[y][x], end=' ')
            else:
                print('X', end=' ')
        print()


def ai_solve(board, num_mines):
    size = len(board)
    revealed = set()
    flagged = set()
    while len(revealed) < size * size - num_mines:  # 30 is the number of mines.
        min_prob = float('inf')
        best_cell = None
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


def main():
    size = 16
    mines = 40
    success = 0
    trials = 10  # Reduced to 10 for brevity. You can increase this number for more runs.
    for _ in range(trials):
        board = create_board(size, mines)
        solved, revealed, flagged = ai_solve(board, mines)
        print("Final Board:")
        print_board(board, revealed, flagged)
        print()
        if solved:
            success += 1
    print(f"Success Rate: {success / trials * 100}%")


if __name__ == "__main__":
    main()
