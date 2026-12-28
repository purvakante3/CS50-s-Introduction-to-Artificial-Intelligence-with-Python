"""
Tic-Tac-Toe AI using the minimax algorithm.
"""

import copy

X = "X"
O = "O"
EMPTY = None


def initial_state():
    """Return an empty 3x3 board."""
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    """Return the player who has the next turn."""
    x_count = sum(row.count(X) for row in board)
    o_count = sum(row.count(O) for row in board)
    return X if x_count == o_count else O


def actions(board):
    """Return a set of all possible (i, j) moves."""
    return {
        (i, j)
        for i in range(3)
        for j in range(3)
        if board[i][j] == EMPTY
    }


def result(board, action):
    """Return the board after making the given move."""
    if action not in actions(board):
        raise ValueError("Invalid action")

    new_board = copy.deepcopy(board)
    i, j = action
    new_board[i][j] = player(board)
    return new_board


def winner(board):
    """Return the winner of the game, if there is one."""
    for row in board:
        if row[0] is not EMPTY and row[0] == row[1] == row[2]:
            return row[0]

    for j in range(3):
        if board[0][j] is not EMPTY and board[0][j] == board[1][j] == board[2][j]:
            return board[0][j]

    if board[0][0] is not EMPTY and board[0][0] == board[1][1] == board[2][2]:
        return board[0][0]

    if board[0][2] is not EMPTY and board[0][2] == board[1][1] == board[2][0]:
        return board[0][2]

    return None


def terminal(board):
    """Return True if the game is over."""
    return winner(board) is not None or all(
        cell is not EMPTY for row in board for cell in row
    )


def utility(board):
    """Return 1 if X won, -1 if O won, and 0 otherwise."""
    game_winner = winner(board)
    if game_winner == X:
        return 1
    if game_winner == O:
        return -1
    return 0


def minimax(board):
    """Return the optimal move for the current player."""
    if terminal(board):
        return None

    if player(board) == X:
        best_score = float("-inf")
        best_move = None

        for action in sorted(actions(board)):
            score = min_value(result(board, action))
            if score > best_score:
                best_score = score
                best_move = action

        return best_move

    best_score = float("inf")
    best_move = None

    for action in sorted(actions(board)):
        score = max_value(result(board, action))
        if score < best_score:
            best_score = score
            best_move = action

    return best_move


def max_value(board):
    """Return the maximum utility achievable from this board."""
    if terminal(board):
        return utility(board)

    value = float("-inf")
    for action in actions(board):
        value = max(value, min_value(result(board, action)))
    return value


def min_value(board):
    """Return the minimum utility achievable from this board."""
    if terminal(board):
        return utility(board)

    value = float("inf")
    for action in actions(board):
        value = min(value, max_value(result(board, action)))
    return value
