# 'r' = red, 'b' = black, '.' = empty. board[0] is rank 1 (red side), column 0 is file a.
def new_board():
    return [["r" if (r + c) % 2 == 0 and r < 3 else
             "b" if (r + c) % 2 == 0 and r > 4 else "." for c in range(8)]
            for r in range(8)]

