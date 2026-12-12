"""
Project 5 — Tic-Tac-Toe with minimax and alpha-beta pruning.

X is the maximizing player and O is the minimizing player. A win is scored
from the point of view of X, with a small depth penalty so a faster win is
preferred to a slower one. Alpha-beta pruning returns the same move value as
plain minimax and expands fewer nodes. Perfect play never loses.
"""

from __future__ import annotations

import random

WIN_LINES = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)


def winner(board: list[str]) -> str | None:
    for a, b, c in WIN_LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None


def legal_moves(board: list[str]) -> list[int]:
    return [index for index, cell in enumerate(board) if cell == ""]


def terminal_score(board: list[str], depth: int) -> int | None:
    who = winner(board)
    if who == "X":
        return 10 - depth
    if who == "O":
        return depth - 10
    if not legal_moves(board):
        return 0
    return None


def _search(board: list[str], maximizing: bool, alpha: int, beta: int, depth: int, counter: list[int], prune: bool) -> int:
    counter[0] += 1
    score = terminal_score(board, depth)
    if score is not None:
        return score
    if maximizing:
        best = -10**9
        for move in legal_moves(board):
            board[move] = "X"
            value = _search(board, False, alpha, beta, depth + 1, counter, prune)
            board[move] = ""
            best = max(best, value)
            alpha = max(alpha, best)
            if prune and beta <= alpha:
                break
        return best
    best = 10**9
    for move in legal_moves(board):
        board[move] = "O"
        value = _search(board, True, alpha, beta, depth + 1, counter, prune)
        board[move] = ""
        best = min(best, value)
        beta = min(beta, best)
        if prune and beta <= alpha:
            break
    return best


def best_move(board: list[str], player: str, prune: bool = True) -> tuple[int, int, int]:
    """Return (move, value, nodes visited). Value is always from X's point of view."""
    if player not in {"X", "O"}:
        raise ValueError("player must be X or O")
    counter = [0]
    alpha = -10**9
    beta = 10**9
    chosen = None
    chosen_value = None
    for move in legal_moves(board):
        board[move] = player
        if player == "X":
            value = _search(board, False, alpha, beta, 1, counter, prune)
            better = chosen_value is None or value > chosen_value
        else:
            value = _search(board, True, alpha, beta, 1, counter, prune)
            better = chosen_value is None or value < chosen_value
        board[move] = ""
        if better:
            chosen = move
            chosen_value = value
        if player == "X":
            alpha = max(alpha, value)
        else:
            beta = min(beta, value)
    if chosen is None or chosen_value is None:
        raise RuntimeError("No legal move.")
    return chosen, chosen_value, counter[0]


def format_board(board: list[str]) -> str:
    cells = [cell if cell else str(index + 1) for index, cell in enumerate(board)]
    rows = [" " + " | ".join(cells[start : start + 3]) for start in (0, 3, 6)]
    return "\n-----------\n".join(rows)


def empty_board() -> list[str]:
    return [""] * 9


def play_game(ai_player: str = "O", opponent: str = "random", seed: int = 0) -> tuple[str | None, list[str]]:
    """Play one game. Opponent 'random' uses the seed; 'weak' always takes the lowest index."""
    rng = random.Random(seed)
    board = empty_board()
    turn = "X"
    while winner(board) is None and legal_moves(board):
        if turn == ai_player or opponent == "perfect":
            move, _, _ = best_move(board, turn, prune=True)
        elif opponent == "weak":
            move = legal_moves(board)[0]
        else:
            move = rng.choice(legal_moves(board))
        board[move] = turn
        turn = "O" if turn == "X" else "X"
    return winner(board), board


def tournament(games: int = 20) -> dict:
    """Hard AI against a random opponent, once as X and once as O."""
    summary = {"X": {"win": 0, "loss": 0, "draw": 0}, "O": {"win": 0, "loss": 0, "draw": 0}}
    for ai_player in ("X", "O"):
        for seed in range(games):
            result, _ = play_game(ai_player=ai_player, opponent="random", seed=seed)
            if result is None:
                summary[ai_player]["draw"] += 1
            elif result == ai_player:
                summary[ai_player]["win"] += 1
            else:
                summary[ai_player]["loss"] += 1
    return summary


def run_demo() -> str:
    lines = [
        "Tic-Tac-Toe: minimax with alpha-beta pruning",
        "X maximizes, O minimizes. A faster win scores better than a slower win.",
        "",
    ]

    probe = ["X", "X", "", "O", "", "", "", "", ""]
    plain_move, plain_value, plain_nodes = best_move(probe, "X", prune=False)
    pruned_move, pruned_value, pruned_nodes = best_move(probe[:], "X", prune=True)
    lines.append("Position: X can win immediately on the top row.")
    lines.append(format_board(probe))
    lines.append(f"Minimax move: {plain_move + 1}  value: {plain_value}  nodes: {plain_nodes}")
    lines.append(f"Alpha-beta move: {pruned_move + 1}  value: {pruned_value}  nodes: {pruned_nodes}")
    lines.append("Both searches choose the winning move. Alpha-beta visits fewer nodes.")
    lines.append("")

    opening_move, opening_value, opening_nodes = best_move(empty_board(), "X", prune=True)
    lines.append("Empty board, X to move, alpha-beta:")
    lines.append(f"First move: cell {opening_move + 1}, value {opening_value}, nodes {opening_nodes}")
    lines.append("Value 0 means perfect play from here ends in a draw.")
    lines.append("")

    lines.append("Sample game: human plays the lowest-numbered free cell, AI plays O.")
    board = empty_board()
    turn = "X"
    move_number = 1
    while winner(board) is None and legal_moves(board):
        if turn == "X":
            move = legal_moves(board)[0]
            actor = "User"
        else:
            move, _, _ = best_move(board, "O", prune=True)
            actor = "AI"
        board[move] = turn
        lines.append(f"Move {move_number}: {actor} plays cell {move + 1}")
        lines.append(format_board(board))
        lines.append("")
        turn = "O" if turn == "X" else "X"
        move_number += 1
    result = winner(board)
    lines.append(f"Winner: {result if result else 'Draw'}")
    lines.append("")

    results = tournament(20)
    lines.append("Evaluation: 20 games against a random opponent in each seat.")
    for seat, counts in results.items():
        lines.append(
            f"AI as {seat}: wins {counts['win']}, draws {counts['draw']}, losses {counts['loss']}"
        )
    lines.append("A perfect player does not lose. Draws are expected when the opponent happens to play well.")
    return "\n".join(lines).rstrip() + "\n"


def interactive() -> None:
    print("Tic-Tac-Toe. You are X. The AI is O and uses alpha-beta minimax.")
    print("Choose a mode: hard (perfect) or easy (random).")
    while True:
        mode = input("Mode [hard/easy]: ").strip().lower()
        if mode in {"hard", "easy"}:
            break
        print("Type hard or easy.")
    board = empty_board()
    rng = random.Random()
    print(format_board(board))
    while winner(board) is None and legal_moves(board):
        while True:
            raw = input("Your move (1-9): ").strip()
            if raw.isdigit() and int(raw) - 1 in legal_moves(board):
                move = int(raw) - 1
                break
            print("Choose an empty cell number.")
        board[move] = "X"
        print(format_board(board))
        if winner(board) or not legal_moves(board):
            break
        if mode == "easy":
            ai_move = rng.choice(legal_moves(board))
        else:
            ai_move, _, _ = best_move(board, "O", prune=True)
        board[ai_move] = "O"
        print(f"AI plays cell {ai_move + 1}")
        print(format_board(board))
    result = winner(board)
    print("Winner: " + (result if result else "Draw"))
