from board.board import new_board

VALUES = {"r": 100, "R": 150, "b": -100, "B": -150, ".": 0}  # capitals are kings, 3:2 ratio from Samuel (1959)
WIN = 100_000
DRAW_PLIES = 80  # 40 moves each with no capture or man move


class GameState:
    """One checkers position. Red moves up the board and is the maximizing player.

    A move is a tuple of (row, col) squares, so a multi-jump is one move:
    ((2, 0), (4, 2), (6, 4))
    """

    def __init__(self, board=None, turn="b", ply=0, quiet=0):
        self.board = board or new_board()
        self.turn = turn    # black moves first
        self.ply = ply      # half-moves played so far
        self.quiet = quiet  # half-moves since a capture or man move
        self._moves = None

    def get_legal_moves(self):
        if self._moves is None:
            mine = [(r, c) for r in range(8) for c in range(8)
                    if self.board[r][c].lower() == self.turn]
            jumps = [m for sq in mine for m in self._jumps(self.board, (sq,))]
            # Captures are forced
            self._moves = jumps or [m for sq in mine for m in self._steps(sq)]
        return self._moves

    def make_move(self, move):
        board = [row[:] for row in self.board]
        (r, c), (end_r, end_c) = move[0], move[-1]
        piece = board[r][c]
        board[r][c] = "."
        for (r1, c1), (r2, c2) in zip(move, move[1:]):
            if abs(r2 - r1) == 2:
                board[(r1 + r2) // 2][(c1 + c2) // 2] = "."
        capture = abs(move[1][0] - r) == 2
        quiet = 0 if capture or piece.islower() else self.quiet + 1
        if end_r == (7 if self.turn == "r" else 0):
            piece = piece.upper()
        board[end_r][end_c] = piece
        return GameState(board, "b" if self.turn == "r" else "r", self.ply + 1, quiet)

    def is_terminal(self):
        return self.quiet >= DRAW_PLIES or not self.get_legal_moves()

    def winner(self):
        """'r' or 'b', or None if the game is drawn or still going."""
        if self.get_legal_moves():
            return None
        return "b" if self.turn == "r" else "r"

    def evaluate(self):
        winner = self.winner()
        if winner:
            # Subtracting ply makes faster wins score better
            return (WIN - self.ply) * (1 if winner == "r" else -1)
        if self.quiet >= DRAW_PLIES:
            return 0
        score = 0
        for r, row in enumerate(self.board):
            for piece in row:
                score += VALUES[piece]
                # Small bonus for men closer to being crowned
                if piece == "r":
                    score += r
                elif piece == "b":
                    score -= 7 - r
        return score

    def _directions(self, piece):
        rows = (1, -1) if piece.isupper() else (1,) if piece == "r" else (-1,)
        return [(dr, dc) for dr in rows for dc in (-1, 1)]

    def _steps(self, sq):
        r, c = sq
        return [(sq, (r + dr, c + dc)) for dr, dc in self._directions(self.board[r][c])
                if on_board(r + dr, c + dc) and self.board[r + dr][c + dc] == "."]

    def _jumps(self, board, path):
        """Every complete jump sequence that continues from path."""
        r, c = path[-1]
        piece = board[r][c]
        enemy = "b" if self.turn == "r" else "r"
        found = []
        for dr, dc in self._directions(piece):
            end_r, end_c = r + 2 * dr, c + 2 * dc
            if (not on_board(end_r, end_c) or board[end_r][end_c] != "."
                    or board[r + dr][c + dc].lower() != enemy):
                continue
            after = [row[:] for row in board]
            after[r][c] = after[r + dr][c + dc] = "."
            after[end_r][end_c] = piece
            new_path = path + ((end_r, end_c),)
            crowned = piece.islower() and end_r in (0, 7)  # crowning ends the turn
            found += [new_path] if crowned else self._jumps(after, new_path) or [new_path]
        return found


def on_board(r, c):
    return 0 <= r < 8 and 0 <= c < 8
