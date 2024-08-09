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
        self.in_check = False
        self.pins = []
        self.checks = []


    def in_board(self, r, c):
        return ((0 <= r <= 7) and (0 <= c <= 7))

    def make_move(self, move: "Move") -> None:
        self.board[move.start_row][move.start_col] = '--'
        self.board[move.end_row][move.end_col] = move.piece_moved
        self.move_log.append(move)
        self.whiteToMove = not self.whiteToMove

        if move.piece_moved == 'wK':
            self.white_king_position = (move.end_row, move.end_col)
        elif move.piece_moved == 'bK':
            self.black_king_position = (move.end_row, move.end_row)

        if move.is_pawn_promotion:
            self.board[move.end_row][move.end_col] = move.piece_moved[0] + 'Q'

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
        self.in_check, self.pins, self.checks = self.get_pins_and_checks()

        if self.whiteToMove:
            king_row, king_col = self.white_king_position
        else:
            king_row, king_col = self.black_king_position

        if self.in_check:
            if len(self.checks) == 1:
                check = self.checks[0]  # check information
                check_row = check[0]
                check_col = check[1]
                piece_checking = self.board[check_row][check_col]
                # Squares pieces can move to, to block the check or capture the attacking piece
                valid_squares: List[Tuple[int, int]] = [(check_row, check_col)]

                # If the attacking piece is not a knight, add squares between the king and the attacker to valid_squares
                if piece_checking[1] != "N":
                    for i in range(1, 8):
                        valid_square = (king_row + i * check[2], king_col + i * check[3])
                        if self.in_board(*valid_square):
                            valid_squares.append(valid_square)
                            if valid_square == (check_row, check_col):
                                break
                        else:
                            break
                print("Valid squares:", valid_squares)
                print("All possible moves:", [(move.piece_moved, move.start_row, move.start_col, move.end_row, move.end_col) for move in self.get_all_possible_moves()])
                valid_moves = [move for move in self.get_all_possible_moves() if move.piece_moved[1] == 'K' or (move.end_row, move.end_col) in valid_squares]


            else:
                self.get_king_moves(king_row, king_col, valid_moves)

        else:
            valid_moves = self.get_all_possible_moves()

        if len(valid_moves) == 0:
            if self.in_check: self.checkmate = True
            else: self.stalemate = True

        else:
            self.checkmate = self.stalemate = False

        return valid_moves


    def get_pins_and_checks(self) -> Tuple[bool, List, List]:
        print("get pins called")

        def can_attack_king(piece: str, piece_location: Tuple[int, int], king_location: Tuple[int, int], direction: Tuple[int, int]) -> bool:
            # Determine if a piece can attack the king from a specific direction
            if piece == 'R' and direction in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                return True
            if piece == 'B' and direction in [(1, 1), (-1, -1), (1, -1), (-1, 1)]:
                return True
            if piece == 'Q':
                return True
            if piece == 'P' and ((king_location[0] - piece_location[0] == 1 and self.whiteToMove) or (king_location[0] - piece_location[0] == -1 and not self.whiteToMove)) and abs(king_location[1] - piece_location[1]) == 1:
                return True
            if piece == 'K' and (abs(king_location[0] - piece_location[0]) == 1 and abs(king_location[1] - piece_location[1]) == 1):
                return True
            return False



        pins, checks, in_check = [], [], False
        if self.whiteToMove:
            enemy, ally = 'b', 'w'
            king_row, king_col = self.white_king_position
        else:
            enemy, ally = 'w', 'b'
            king_row, king_col = self.black_king_position

        directions = ((-1, 0), (0, -1), (1, 0), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))

        for direction in directions:
            possible_pin = ()
            dr = king_row + direction[0]
            dc = king_col + direction[1]

            while self.in_board(dr, dc):
                piece = self.board[dr][dc]
                if piece[0] == ally and piece[1] != 'K':
                    print("possible pin number 1")
                    if possible_pin == ():
                        possible_pin = (dr, dc, direction[0], direction[1])
                    else:
                        break

                elif piece[0] == enemy:
                    print("calling king attack")
                    if can_attack_king(piece[1], (dr, dc), (king_row, king_col), direction):
                        print("can attack returned True", piece[1])
                        if possible_pin == ():
                            in_check = True
                            checks.append((dr, dc, direction[0], direction[1]))
                            break
                        else:
                            pins.append(possible_pin)
                            break
                    else:
                        break

                print("incrementing in the same direction")
                dr = dr + direction[0]
                dc = dc + direction[1]

        knight_moves = ((-2, -1), (-2, 1), (-1, 2), (1, 2), (2, -1), (2, 1), (-1, -2), (1, -2))
        for move in knight_moves:
            dr = king_row + move[0]
            dc = king_col + move[1]
            if self.in_board(dr, dc):
                piece = self.board[dr][dc]
                if piece[0] == enemy and piece[1] == "N":  # enemy knight attacking a king
                    in_check = True
                    checks.append((dr, dc, move[0], move[1]))


        return in_check, pins, checks


    def king_in_check(self) -> bool:
        if self.whiteToMove:
            return self.square_under_attack(self.white_king_position[0], self.white_king_position[1])
        else:
            return self.square_under_attack(self.black_king_position[0], self.black_king_position[1])


    def square_under_attack(self, r, c) -> bool:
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

        piece_pinned = False
        pin_direction = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piece_pinned = True
                pin_direction = (self.pins[i][2], self.pins[i][3])
                self.pins.remove(self.pins[i])
                break
        # bug: rows beyond the board
        if self.whiteToMove:
            if self.board[r-1][c] == '--' and ((not piece_pinned) or pin_direction == (-1, 0)):
                moves.append(Move((r, c), (r-1, c), self.board))
                if r == 6 and self.board[r-2][c] == '--':
                    moves.append(Move((r, c), (r-2, c), self.board))

            if c-1 >= 0 and ((not piece_pinned) or pin_direction == (-1, -1)):
                if self.board[r-1][c-1][0] == 'b':
                    moves.append(Move((r, c), (r-1, c-1), self.board))

            if c+1 <= 7 and ((not piece_pinned) or pin_direction == (-1, 1)):
                if self.board[r-1][c+1][0] == 'b':
                    moves.append(Move((r, c), (r-1, c+1), self.board))

        else:
            if self.board[r+1][c] == '--' and ((not piece_pinned) or pin_direction == (1, 0)):
                moves.append(Move((r, c), (r+1, c), self.board))
                if r == 1 and self.board[r+2][c] == '--':
                    moves.append(Move((r, c), (r+2, c), self.board))

            if c-1 >= 0 and ((not piece_pinned) or pin_direction == (1, -1)):
                if self.board[r+1][c-1][0] == 'w':
                    moves.append(Move((r, c), (r+1, c-1), self.board))

            if c+1 <= 7 and ((not piece_pinned) or pin_direction == (1, 1)):
                if self.board[r+1][c+1][0] == 'w':
                    moves.append(Move((r, c), (r+1, c+1), self.board))

    def get_knight_moves(self, r, c, moves) -> None:

        piece_pinned = False
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piece_pinned = True
                self.pins.remove(self.pins[i])
                break

        opponent = 'b'
        if not self.whiteToMove: opponent = 'w'
        directions = ((2, 1), (2, -1), (1, -2), (-1, -2), (-2, 1), (-2, -1), (1, 2), (-1, 2))
        for direction in directions:
            dr = r + direction[0]
            dc = c + direction[1]
            if self.in_board(dr, dc) and ((self.board[dr][dc] == '--') or (self.board[dr][dc][0] == opponent)) and not piece_pinned:
                moves.append(Move((r, c), (dr, dc), self.board))


    def get_bishop_moves(self, r, c, moves) -> None:

        piece_pinned = False
        pin_direction = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piece_pinned = True
                pin_direction = (self.pins[i][2], self.pins[i][3])
                self.pins.remove(self.pins[i])
                break

        opponent = 'b'
        if not self.whiteToMove: opponent = 'w'
        directions = ((1, 1), (1, -1), (-1, -1), (-1, 1))
        for direction in directions:
            dr = r + direction[0]
            dc = c + direction[1]
            while self.in_board(dr, dc) and ((self.board[dr][dc] == '--') or (self.board[dr][dc][0] == opponent)) and ((not piece_pinned) or ((pin_direction == direction) or (pin_direction == (-direction[0], -direction[1])))):
                print("getting bishop moves")
                moves.append(Move((r, c), (dr, dc), self.board))
                if self.board[dr][dc][0] == opponent: break
                dr = dr + direction[0]
                dc = dc + direction[1]

    def get_rook_moves(self, r, c, moves) -> None:

        piece_pinned = False
        pin_direction = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piece_pinned = True
                pin_direction = (self.pins[i][2], self.pins[i][3])
                if self.board[r][c][1] != "Q":  # can't remove queen from pin on rook moves, only remove it on bishop moves
                    self.pins.remove(self.pins[i])
                break

        opponent = 'b'
        if not self.whiteToMove: opponent = 'w'
        directions = ((0, -1), (0, 1), (1, 0), (-1, 0))
        for direction in directions:
            dr = r + direction[0]
            dc = c + direction[1]
            while self.in_board(dr, dc) and ((self.board[dr][dc] == '--') or (self.board[dr][dc][0] == opponent)) and ((not piece_pinned) or (pin_direction == direction) or (pin_direction == (-direction[0], -direction[1]))):
                print("getting rook moves")
                moves.append(Move((r, c), (dr, dc), self.board))
                if self.board[dr][dc][0] == opponent: break
                dr = dr + direction[0]
                dc = dc + direction[1]


    def get_king_moves(self, r, c, moves) -> None:
        opponent = 'b' if self.whiteToMove else 'w'
        directions = ((-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1))
        for direction in directions:
            dr = r + direction[0]
            dc = c + direction[1]
            if self.in_board(dr, dc):
                if ((self.board[dr][dc] == '--') or (self.board[dr][dc][0] == opponent)):

                    # Move king to the new square temporarily
                    self.board[r][c] = '--'
                    if self.whiteToMove:
                        self.white_king_position = (dr, dc)
                    else:
                        self.black_king_position = (dr, dc)

                    in_check, _, _ = self.get_pins_and_checks()

                    self.board[r][c] = 'wK' if self.whiteToMove else 'bK'
                    # If the king is not in check, the move is valid
                    if not in_check:
                        moves.append(Move((r, c), (dr, dc), self.board))
                        print(f"king's move from {(r, c)} to {(dr, dc)}")

                    # Move the king back to the original square
                    if self.whiteToMove:
                        self.white_king_position = (r, c)
                    else:
                        self.black_king_position = (r, c)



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
        self.is_pawn_promotion = (self.piece_moved == "wP" and self.end_row == 0) or (
                self.piece_moved == "bP" and self.end_row == 7)

    def __eq__(self, other: "Move") -> bool:
        if isinstance(other, Move):
            return self.id == other.id

    def get_chess_notation(self) -> str:
        return self.get_rank_file(self.start_row, self.start_col) + \
        self.get_rank_file(self.end_row, self.end_col)

    def get_rank_file(self, row, col) -> str:
        return self.cols_to_files[col] + self.rows_to_ranks[row]
