"""Search depth tuning: how strong is each setting, and how long does it take?

Every setting plays the same fixed-depth opponent, half the games as each color.
Prints a markdown table.
Usage (from the project root):
       python -m tuning.benchmark depth 2 4 6      (fixed depths)
       python -m tuning.benchmark time 0.5 1 2     (iterative deepening, seconds per move)
"""
import sys
import time
from multiprocessing import Pool

from Logic.alpha_beta import best_move, iterative_deepening
from Logic.game_state import GameState

GAMES = 20     # per setting
YARDSTICK = 6  # depth of the fixed opponent
MAX_DEPTH = 20
WORKERS = 10   # games played at once


def play_game(job):
    """Play one game. Returns (value, 'win'/'loss'/'draw', seconds for each move)."""
    mode, value, color = job
    state = GameState()
    times = []
    while not state.is_terminal():
        if state.turn == color:
            start = time.perf_counter()
            if mode == "depth":
                move = best_move(state, int(value))
            else:
                move = iterative_deepening(state, value, MAX_DEPTH)
            times.append(time.perf_counter() - start)
        else:
            move = best_move(state, YARDSTICK)
        state = state.make_move(move)
    winner = state.winner()
    return value, "draw" if winner is None else "win" if winner == color else "loss", times


if __name__ == "__main__":
    mode, values = sys.argv[1], [float(v) for v in sys.argv[2:]]
    # Slowest settings first, so they aren't left until the end
    jobs = [(mode, v, "rb"[i % 2]) for v in sorted(values, reverse=True) for i in range(GAMES)]

    print(f"| {mode} | win | draw | loss | score | avg s/move | max s/move |")
    print("|---|---|---|---|---|---|---|", flush=True)
    played = {v: [] for v in values}
    with Pool(WORKERS) as pool:
        for value, result, times in pool.imap_unordered(play_game, jobs):
            played[value].append((result, times))
            if len(played[value]) < GAMES:
                continue
            results = [r for r, _ in played[value]]
            times = [t for _, ts in played[value] for t in ts]
            win, draw, loss = (results.count(r) for r in ("win", "draw", "loss"))
            print(f"| {value:g} | {win} | {draw} | {loss} | {(win + draw / 2) / GAMES:.0%} "
                  f"| {sum(times) / len(times):.3f} | {max(times):.2f} |", flush=True)
