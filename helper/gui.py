import tkinter as tk

from Logic.alpha_beta import iterative_deepening

S = 70  # square size in pixels
COLORS = {"r": "#cc0000", "b": "#2b2b2b"}
NAMES = {"r": "Red", "b": "Black"}


class CheckersGUI:
    """Click a piece, then click where it goes. For a multi-jump, click each landing square."""

    def __init__(self, state, human="r", time_left=2, max_depth=20):
        self.state = state
        self.human = human
        self.time_left = time_left
        self.max_depth = max_depth
        self.path = ()  # squares clicked so far this turn
        self.last = ()  # last move played

        self.root = tk.Tk()
        self.root.title("VERA Checkers")
        self.status = tk.Label(self.root, font=("Segoe UI", 14))
        self.status.pack(pady=5)
        self.canvas = tk.Canvas(self.root, width=S * 8 + 40, height=S * 8 + 40)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_click)
        self.next_turn()

    def next_turn(self):
        self.draw()
        if self.state.is_terminal():
            winner = self.state.winner()
            self.status["text"] = f"{NAMES[winner]} wins!" if winner else "Draw"
        elif self.state.turn == self.human:
            start, landing = self.state.get_legal_moves()[0][:2]
            must_jump = abs(landing[0] - start[0]) == 2
            self.status["text"] = "Your turn" + (" (you must jump)" if must_jump else "")
        else:
            self.status["text"] = "VERA is thinking..."
            self.root.after(300, self.ai_move)

    def ai_move(self):
        self.play(iterative_deepening(self.state, self.time_left, self.max_depth))

    def play(self, move):
        self.state = self.state.make_move(move)
        self.path, self.last = (), move
        self.next_turn()

    def matching_moves(self, path):
        return [m for m in self.state.get_legal_moves() if m[:len(path)] == path]

    def on_click(self, event):
        if self.state.turn != self.human or self.state.is_terminal():
            return
        square = (7 - (event.y - 10) // S, (event.x - 30) // S)
        path = self.path + (square,)
        if path in self.state.get_legal_moves():
            self.play(path)
            return
        if self.matching_moves(path):
            self.path = path
        elif len(self.path) < 2:  # can't switch pieces in the middle of a jump
            self.path = (square,) if self.matching_moves((square,)) else ()
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        # Mid-jump, show the board as it looks after the jumps clicked so far
        board = self.state.make_move(self.path).board if len(self.path) > 1 else self.state.board
        n = len(self.path)
        targets = {m[n] for m in self.matching_moves(self.path)} if n else set()
        movable = ({m[0] for m in self.state.get_legal_moves()}
                   if self.state.turn == self.human and not self.state.is_terminal() else set())

        for r in range(8):
            y = (7 - r) * S + 10
            self.canvas.create_text(15, y + S // 2, text=str(r + 1))
            self.canvas.create_text(r * S + 30 + S // 2, S * 8 + 25, text="abcdefgh"[r])
            for c in range(8):
                x = c * S + 30
                fill = "#0a5c2a" if (r + c) % 2 == 0 else "#fffbd9"
                if (r, c) in self.last:
                    fill = "#3d8f5a"
                self.canvas.create_rectangle(x, y, x + S, y + S, outline="", fill=fill)
                piece = board[r][c]
                if piece != ".":
                    selected = n and (r, c) == self.path[-1]
                    can_move = not n and (r, c) in movable
                    outline = "#ffd700" if selected else "#ffffff" if can_move else "#111"
                    self.canvas.create_oval(x + 8, y + 8, x + S - 8, y + S - 8, width=3,
                                            fill=COLORS[piece.lower()], outline=outline)
                    if piece.isupper():
                        self.canvas.create_text(x + S // 2, y + S // 2, text="K",
                                                fill="#ffd700", font=("Segoe UI", 20, "bold"))
                if (r, c) in targets:
                    self.canvas.create_oval(x + 26, y + 26, x + S - 26, y + S - 26,
                                            fill="#ffd700", outline="")


def show(state):
    CheckersGUI(state).root.mainloop()
