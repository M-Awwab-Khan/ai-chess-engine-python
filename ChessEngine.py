"""
Storing all the information about the current state of chess game.
Determining valid moves at current state.
It will keep move log.
"""
from typing import List, Tuple, Dict

class GameState:
    def __init__(self):
        """
        Board is an 8x8 2d list, each element in list has 2 characters.
        The first character represents the color of the piece: 'b' or 'w'.
        The second character represents the type of the piece: 'R', 'N', 'B', 'Q', 'K' or 'p'.
        "--" represents an empty space with no piece.
        """
        self.board: List[List[str]] = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bP", "bP", "bP", "bP", "bP", "bP", "bP", "bP"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["--", "--", "--", "--", "--", "--", "--", "--"],
            ["wP", "wP", "wP", "wP", "wP", "wP", "wP", "wP"],
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]]

        self.get_moves_functions: Dict[str, function] = {
            'P': self.get_pawn_moves,
            'R': self.get_rook_moves,
            'N': self.get_knight_moves,
            'K': self.get_king_moves,
            'Q': self.get_queen_moves,
            'B': self.get_bishop_moves
        }

        self.whiteToMove: bool = True
        self.move_log: List[Move] = []
        self.white_king_position = (7, 4)
        self.black_king_position = (0, 4)
        self.checkmate = False
        self.stalemate = False

    def make_move(self, move: "Move") -> None:
        self.board[move.start_row][move.start_col] = '--'
        self.board[move.end_row][move.end_col] = move.piece_moved
        self.move_log.append(move)
        self.whiteToMove = not self.whiteToMove

        if move.piece_moved == 'wK':
            self.white_king_position = (move.end_row, move.end_col)
        elif move.piece_moved == 'bK':
            self.black_king_position = (move.end_row, move.end_row)

    def undo_move(self) -> None:
        if len(self.move_log):
            move = self.move_log.pop()
            self.board[move.start_row][move.start_col] = move.piece_moved
            self.board[move.end_row][move.end_col] = move.piece_captured
            self.whiteToMove = not self.whiteToMove

            if move.piece_moved == 'wK':
                self.white_king_position = (move.start_row, move.start_col)
            elif move.piece_moved == 'bK':
                self.black_king_position = (move.start_row, move.start_col)

    def get_valid_moves(self) -> List:
        # valid moves of whtie
        valid_moves = self.get_all_possible_moves()

        for i in range(len(valid_moves)-1, -1, -1):

            self.make_move(valid_moves[i]) # IMAGINE white made a move now its opponent's turn
            self.whiteToMove = not self.whiteToMove
            # now check if white's king is in check
            if self.in_check(): # if white's king is in check remove that white's move from valid moves
                valid_moves.remove(valid_moves[i])

            # undo the move white has just made
            self.undo_move()
            self.whiteToMove = not self.whiteToMove

        if len(valid_moves) == 0:
            if self.in_check(): self.checkmate = True
            else: self.stalemate = True

        else:
            self.checkmate = self.stalemate = False

        return valid_moves



    def in_check(self):
        if self.whiteToMove:
            return self.square_under_attack(self.white_king_position[0], self.white_king_position[1])
        else:
            return self.square_under_attack(self.black_king_position[0], self.black_king_position[1])


    def square_under_attack(self, r, c):
        self.whiteToMove = not self.whiteToMove
        opponent_moves = self.get_all_possible_moves() # generate all possible moves of black
        self.whiteToMove = not self.whiteToMove

        for move in opponent_moves:
            if move.end_row == r and move.end_col == c:
                return True
        return False




    def get_all_possible_moves(self) -> List:
        moves = []
        for r in range(8):
            for c in range(8):
                player, piece = self.board[r][c]
                if (player == 'w' and self.whiteToMove) or (player == 'b' and not self.whiteToMove):
                    self.get_moves_functions[piece](r, c, moves)

        return moves

    def get_pawn_moves(self, r, c, moves) -> None:
        # bug: rows beyond the board
        if self.whiteToMove:
            if self.board[r-1][c] == '--':
                moves.append(Move((r, c), (r-1, c), self.board))
                if r == 6 and self.board[r-2][c] == '--':
                    moves.append(Move((r, c), (r-2, c), self.board))

            if c-1 >= 0:
                if self.board[r-1][c-1][0] == 'b':
                    moves.append(Move((r, c), (r-1, c-1), self.board))

            if c+1 <= 7:
                if self.board[r-1][c+1][0] == 'b':
                    moves.append(Move((r, c), (r-1, c+1), self.board))

        else:
            if self.board[r+1][c] == '--':
                moves.append(Move((r, c), (r+1, c), self.board))
                if r == 1 and self.board[r+2][c] == '--':
                    moves.append(Move((r, c), (r+2, c), self.board))

            if c-1 >= 0:
                if self.board[r+1][c-1][0] == 'w':
                    moves.append(Move((r, c), (r+1, c-1), self.board))

            if c+1 <= 7:
                if self.board[r+1][c+1][0] == 'w':
                    moves.append(Move((r, c), (r+1, c+1), self.board))

    def get_knight_moves(self, r, c, moves) -> None:
        opponent = 'b'
        if not self.whiteToMove: opponent = 'w'
        directions = ((2, 1), (2, -1), (1, -2), (-1, -2), (-2, 1), (-2, -1), (1, 2), (-1, 2))
        for direction in directions:
            dr = r + direction[0]
            dc = c + direction[1]
            if (0 <= dr <= 7) and (0 <= dc <= 7) and ((self.board[dr][dc] == '--') or (self.board[dr][dc][0] == opponent)):
                moves.append(Move((r, c), (dr, dc), self.board))


    def get_bishop_moves(self, r, c, moves) -> None:
        opponent = 'b'
        if not self.whiteToMove: opponent = 'w'
        directions = ((1, 1), (1, -1), (-1, -1), (-1, 1))
        for direction in directions:
            dr = r + direction[0]
            dc = c + direction[1]
            while ((0 <= dr <= 7) and (0 <= dc <= 7)) and((self.board[dr][dc] == '--') or (self.board[dr][dc][0] == opponent)):
                moves.append(Move((r, c), (dr, dc), self.board))
                if self.board[dr][dc][0] == opponent: break
                dr = dr + direction[0]
                dc = dc + direction[1]

    def get_rook_moves(self, r, c, moves) -> None:
        opponent = 'b'
        if not self.whiteToMove: opponent = 'w'
        directions = ((0, -1), (0, 1), (1, 0), (-1, 0))
        for direction in directions:
            dr = r + direction[0]
            dc = c + direction[1]
            while ((0 <= dr <= 7) and (0 <= dc <= 7)) and ((self.board[dr][dc] == '--') or (self.board[dr][dc][0] == opponent)):
                moves.append(Move((r, c), (dr, dc), self.board))
                if self.board[dr][dc][0] == opponent: break
                dr = dr + direction[0]
                dc = dc + direction[1]


    def get_king_moves(self, r, c, moves) -> None:
        opponent = 'b'
        if not self.whiteToMove: opponent = 'w'
        directions = ((-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1))
        for direction in directions:
            dr = r + direction[0]
            dc = c + direction[1]
            if (0 <= dr <= 7) and (0 <= dc <= 7) and ((self.board[dr][dc] == '--') or (self.board[dr][dc][0] == opponent)):
                moves.append(Move((r, c), (dr, dc), self.board))


    def get_queen_moves(self, r, c, moves) -> None:
        self.get_rook_moves(r, c, moves)
        self.get_bishop_moves(r, c, moves)


class Move:
     # in chess, fields on the board are described by two symbols, one of them being number between 1-8 (which is corresponding to rows)
    # and the second one being a letter between a-f (corresponding to columns), in order to use this notation we need to map our [row][col] coordinates
    # to match the ones used in the original chess game
    ranks_to_rows: Dict[str, int] = {"1": 7, "2": 6, "3": 5, "4": 4,
                     "5": 3, "6": 2, "7": 1, "8": 0}
    rows_to_ranks: Dict[int, str] = {v: k for k, v in ranks_to_rows.items()}
    files_to_cols: Dict[str, int] = {"a": 0, "b": 1, "c": 2, "d": 3,
                     "e": 4, "f": 5, "g": 6, "h": 7}
    cols_to_files: Dict[int, str] = {v: k for k, v in files_to_cols.items()}

    def __init__(self, start_square: Tuple[int, int], end_square: Tuple[int, int], board: List[List[str]]):
        self.start_row = start_square[0]
        self.start_col = start_square[1]
        self.end_row = end_square[0]
        self.end_col = end_square[1]
        self.piece_moved = board[self.start_row][self.start_col]
        self.piece_captured = board[self.end_row][self.end_col]
        self.id = f'{self.start_row}{self.start_col}{self.end_row}{self.end_col}'

    def __eq__(self, other: "Move") -> bool:
        if isinstance(other, Move):
            return self.id == other.id

    def get_chess_notation(self) -> str:
        return self.get_rank_file(self.start_row, self.start_col) + \
        self.get_rank_file(self.end_row, self.end_col)

    def get_rank_file(self, row, col) -> str:
        return self.cols_to_files[col] + self.rows_to_ranks[row]
