from typing import List, Dict, Tuple, Optional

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

    def __init__(self, start_square: Tuple[int, int], end_square: Tuple[int, int], board: List[List[str]], 
                 enpassantPossible: bool = False, is_castle_move: bool = False):
        self.start_row = start_square[0]
        self.start_col = start_square[1]
        self.end_row = end_square[0]
        self.end_col = end_square[1]
        self.piece_moved = board[self.start_row][self.start_col]
        self.piece_captured = board[self.end_row][self.end_col]
        self.id = f'{self.start_row}{self.start_col}{self.end_row}{self.end_col}'

        self.is_pawn_promotion = (self.piece_moved == "wP" and self.end_row == 0) or (
                self.piece_moved == "bP" and self.end_row == 7)

        self.is_enpassant_move = enpassantPossible
        self.is_castle_move = is_castle_move

    def __eq__(self, other: "Move") -> bool:
        if isinstance(other, Move):
            return self.id == other.id

    def get_chess_notation(self) -> str:
        return self.get_rank_file(self.start_row, self.start_col) + \
        self.get_rank_file(self.end_row, self.end_col)

    def get_rank_file(self, row, col) -> str:
        return self.cols_to_files[col] + self.rows_to_ranks[row]
