import tkinter as tk

S = 70  # square size in pixels
COLORS = {"r": "#cc0000", "b": "#2b2b2b"}


def show(board):
    root = tk.Tk()
    root.title("VERA Checkers")
    canvas = tk.Canvas(root, width=S * 8 + 40, height=S * 8 + 40)
    canvas.pack()

    for r in range(8):
        y = (7 - r) * S + 10
        canvas.create_text(15, y + S // 2, text=str(r + 1))
        canvas.create_text(S * r + 40 + S // 2 - 10, S * 8 + 25, text="abcdefgh"[r])
        for c in range(8):
            x = c * S + 30
            canvas.create_rectangle(x, y, x + S, y + S, outline="",
                                    fill="#0a5c2a" if (r + c) % 2 == 0 else "#fffbd9")
            if board[r][c] != ".":
                canvas.create_oval(x + 8, y + 8, x + S - 8, y + S - 8,
                                   fill=COLORS[board[r][c]], outline="#111", width=2)

    root.mainloop()
