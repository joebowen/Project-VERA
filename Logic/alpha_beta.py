import random
import time


def alphabeta(depth: int, alpha: float, beta: float, maximizing_player: bool, game_state, deadline: float = float('inf')) -> float:
    if time.time() > deadline:
        raise TimeoutError
    if depth == 0 or game_state.is_terminal():
        return game_state.evaluate()

    if maximizing_player:
        max_eval = float('-inf')
        for move in game_state.get_legal_moves():
            eval = alphabeta(depth - 1, alpha, beta, False, game_state.make_move(move), deadline)
            max_eval = max(max_eval, eval)
            alpha = max(alpha, eval)
            if beta <= alpha:
                break  # Beta cut-off
        return max_eval
    else:
        min_eval = float('inf')
        for move in game_state.get_legal_moves():
            eval = alphabeta(depth - 1, alpha, beta, True, game_state.make_move(move), deadline)
            min_eval = min(min_eval, eval)
            beta = min(beta, eval)
            if beta <= alpha:
                break  # Alpha cut-off
        return min_eval


def best_move(game_state, depth: int, deadline: float = float('inf')):
    """Pick the best move for whoever's turn it is. Red maximizes, black minimizes."""
    maximizing = game_state.turn == "r"
    alpha, beta = float('-inf'), float('inf')
    moves = list(game_state.get_legal_moves())
    random.shuffle(moves)  
    best = moves[0]
    for move in moves:
        score = alphabeta(depth - 1, alpha, beta, not maximizing, game_state.make_move(move), deadline)
        if maximizing and score > alpha:
            alpha, best = score, move
        elif not maximizing and score < beta:
            beta, best = score, move
    return best


def iterative_deepening(game_state, time_left: float, max_depth: int):
    """Search deeper and deeper until time_left (seconds) runs out, then return the best move."""
    deadline = time.time() + time_left

    # Moves for whoever's turn it is. None means the game is over.
    moves = game_state.get_legal_moves()
    if not moves:
        return None

    best = moves[0]
    for depth in range(1, max_depth + 1):
        try:
            best = best_move(game_state, depth, deadline)
        except TimeoutError:
            break  # Depth didn't finish, so keep the move from the last one that did
    return best
