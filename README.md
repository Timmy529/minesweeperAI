# Minesweeper as a Constraint Satisfaction Problem (CSP) with Backtracking using Forward Checking (Constraint Propagation)
### Due 10/31

## Requirements
1. DONE - AI will keep it's own copy of the board (an N by M array, or list of lists in python) of the dimensions of the board. with the initial values being # indicating unrevealed cells
2. DONE - The AI will then select either a random tile or the center tile (near center if even dimensions) for the first move. 
3. The AI will makes moves by querying the board for each # on it's own board and if it reveals a 0, it will propagate all adjacent tiles possible.
4. DONE - If it's a number hint, update it's solved board with the value, and if it's a mine, mark as an X and return FAILURE.
4. As it reveals tiles, apply a backtracking algorithm (tank solving) to reveal tiles based on constraint satisfaction
5. If the AI suspects a tile is a mine, mark it as an F and move on.
6. Solve until the number of flags match the number of mines reported by the generated board.
7. If the AI encounters a condition where success is not guaranteed, apply a probability based heuristic to calculate the next optimal move.

## Goals
- Win as many games as possible (increase W/L ratio) 
- Do so for a set size and number of mines (say an 8x8 grid with 8 mines. That's a 12.5% mine density)
- Get it the AI working first and foremost (maybe ASCII only at this point)
- Make it look pretty using a graphics and showing turn by turn moves for the presentation

## Probability Rules
1. If number on tile equals number of surrounding tiles, flag & backtrack
2. In all other situations: base_prob = remaining_bombs / remaining_tiles
3. Next, conditional_prob = tile.mine_probability / 100
4. total_conditional_prob = 1.0 x conditional_prob
5. final_cond_prob = (total_conditional_prob x flagged_bombs) / sum(tile.mine_percentage / 100 for tile in adjacent_tiles)
6. final_prob = (base_prob x final_cond_prob) / (base_prob x final_cond_prob + (1 - base_prob))
7. NOTE THIS THIS HAS NOT YET BEEN TESTED