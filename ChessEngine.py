"""
Storing all the information about the current state of chess game.
Determining valid moves at current state.
It will keep move log.
"""
from typing import List, Tuple, Dict
from Move import Move

class CastlingRights:
    def __init__(self, wks, wqs, bks, bqs):
        # White king-side, white queen-side, black king-side, black queen-side
        self.wks = wks  # White king-side castling
        self.wqs = wqs  # White queen-side castling
        self.bks = bks  # Black king-side castling
        self.bqs = bqs  # Black queen-side castling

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
        self.enpassant_square = ()
        
        # Castling rights
        self.current_castling_rights = CastlingRights(True, True, True, True)
        self.castling_rights_log = [CastlingRights(self.current_castling_rights.wks, self.current_castling_rights.wqs,
                                                  self.current_castling_rights.bks, self.current_castling_rights.bqs)]

    def in_board(self, r, c):
        return ((0 <= r <= 7) and (0 <= c <= 7))

    def make_move(self, move: "Move") -> None:
        self.board[move.start_row][move.start_col] = '--'
        self.board[move.end_row][move.end_col] = move.piece_moved
        self.move_log.append(move)
        self.whiteToMove = not self.whiteToMove

        # Update king position
        if move.piece_moved == 'wK':
            self.white_king_position = (move.end_row, move.end_col)
        elif move.piece_moved == 'bK':
            self.black_king_position = (move.end_row, move.end_col)

        # Pawn promotion
        if move.is_pawn_promotion:
            self.board[move.end_row][move.end_col] = move.piece_moved[0] + 'Q'

        # En passant move
        if move.is_enpassant_move:
            move.piece_captured = self.board[move.start_row][move.end_col]
            self.board[move.start_row][move.end_col] = '--'

        # Update en passant square
        if move.piece_moved[1] == 'P' and abs(move.start_row - move.end_row) == 2:
            self.enpassant_square = ((move.start_row + move.end_row)//2, move.start_col)
        else:
            self.enpassant_square = ()
            
        # Castle move - handle rook movement
        if move.is_castle_move:
            # Kingside castle (king moves right)
            if move.end_col - move.start_col == 2:
                # Move the rook from the corner to beside the king
                self.board[move.end_row][move.end_col-1] = self.board[move.end_row][7]
                self.board[move.end_row][7] = '--'
            # Queenside castle (king moves left)
            else:
                # Move the rook from the corner to beside the king
                self.board[move.end_row][move.end_col+1] = self.board[move.end_row][0]
                self.board[move.end_row][0] = '--'
                
        # Update castling rights
        self.update_castling_rights(move)
        self.castling_rights_log.append(CastlingRights(self.current_castling_rights.wks, 
                                                     self.current_castling_rights.wqs,
                                                     self.current_castling_rights.bks, 
                                                     self.current_castling_rights.bqs))

    def undo_move(self) -> None:
        if len(self.move_log):
            move = self.move_log.pop()
            self.board[move.start_row][move.start_col] = move.piece_moved
            self.board[move.end_row][move.end_col] = move.piece_captured
            self.whiteToMove = not self.whiteToMove

            # Update king position
            if move.piece_moved == 'wK':
                self.white_king_position = (move.start_row, move.start_col)
            elif move.piece_moved == 'bK':
                self.black_king_position = (move.start_row, move.start_col)

            # Handle en passant undo
            if move.is_enpassant_move:
                self.board[move.end_row][move.end_col] = '--'
                self.board[move.start_row][move.end_col] = move.piece_captured
                self.enpassant_square = (move.end_row, move.end_col)
            # Reset en passant possibility
            if move.piece_moved[1] == 'P' and abs(move.start_row - move.end_row) == 2:
                self.enpassant_square = ()
                
            # Undo castling move
            if move.is_castle_move:
                # Kingside castling
                if move.end_col - move.start_col == 2:
                    # Move rook back to original position
                    self.board[move.end_row][7] = self.board[move.end_row][move.end_col-1]
                    self.board[move.end_row][move.end_col-1] = '--'
                # Queenside castling
                else:
                    # Move rook back to original position
                    self.board[move.end_row][0] = self.board[move.end_row][move.end_col+1]
                    self.board[move.end_row][move.end_col+1] = '--'
                    
            # Undo castling rights
            self.castling_rights_log.pop()
            self.current_castling_rights = self.castling_rights_log[-1]

    def update_castling_rights(self, move: Move) -> None:
        """Update castling rights based on the move made"""
        # If king is moved, both castling rights are lost
        if move.piece_moved == 'wK':
            self.current_castling_rights.wks = False
            self.current_castling_rights.wqs = False
        elif move.piece_moved == 'bK':
            self.current_castling_rights.bks = False
            self.current_castling_rights.bqs = False
        # If rook is moved, that side's castling right is lost
        elif move.piece_moved == 'wR':
            if move.start_row == 7:
                if move.start_col == 0:  # Queen side rook
                    self.current_castling_rights.wqs = False
                elif move.start_col == 7:  # King side rook
                    self.current_castling_rights.wks = False
        elif move.piece_moved == 'bR':
            if move.start_row == 0:
                if move.start_col == 0:  # Queen side rook
                    self.current_castling_rights.bqs = False
                elif move.start_col == 7:  # King side rook
                    self.current_castling_rights.bks = False
                    
        # If a rook is captured, update castling rights accordingly
        if move.piece_captured == 'wR':
            if move.end_row == 7:
                if move.end_col == 0:
                    self.current_castling_rights.wqs = False
                elif move.end_col == 7:
                    self.current_castling_rights.wks = False
        elif move.piece_captured == 'bR':
            if move.end_row == 0:
                if move.end_col == 0:
                    self.current_castling_rights.bqs = False
                elif move.end_col == 7:
                    self.current_castling_rights.bks = False

    def get_valid_moves(self) -> List:
        # Get information about checks and pins
        self.in_check, self.pins, self.checks = self.get_pins_and_checks()

        # Get king position based on whose turn it is
        if self.whiteToMove:
            king_row, king_col = self.white_king_position
        else:
            king_row, king_col = self.black_king_position

        # Initialize valid_moves list
        valid_moves = []

        if self.in_check:
            if len(self.checks) == 1:  # Only one check
                check = self.checks[0]  # check information
                check_row = check[0]
                check_col = check[1]
                piece_checking = self.board[check_row][check_col]
                
                # Squares pieces can move to to block the check or capture the attacking piece
                valid_squares = [(check_row, check_col)]  # The square of the piece giving check

                # If the attacking piece is not a knight, add squares between the king and the attacker
                if piece_checking[1] != "N":
                    for i in range(1, 8):
                        valid_square = (king_row + i * check[2], king_col + i * check[3])
                        if self.in_board(*valid_square):
                            valid_squares.append(valid_square)
                            if valid_square == (check_row, check_col):
                                break
                        else:
                            break
                
                # Get all possible moves for the current player
                all_moves = self.get_all_possible_moves()
                
                # Filter moves: King moves are always valid; other pieces must block or capture the checking piece
                valid_moves = [move for move in all_moves if 
                               move.piece_moved[1] == 'K' or (move.end_row, move.end_col) in valid_squares]
            else:  # Double check - king must move
                # Create an empty list to store the king moves
                king_moves = []
                
                # Generate all possible king moves
                self.get_king_moves(king_row, king_col, king_moves)
                
                # These are the only valid moves when in double check
                valid_moves = king_moves
        else:  # Not in check
            valid_moves = self.get_all_possible_moves()

        # Check for checkmate or stalemate
        if len(valid_moves) == 0:
            if self.in_check:
                self.checkmate = True
            else:
                self.stalemate = True
        else:
            self.checkmate = False
            self.stalemate = False

        return valid_moves

    def get_pins_and_checks(self) -> Tuple[bool, List, List]:
        print("get pins called")

        def can_attack_king(piece: str, piece_location: Tuple[int, int], king_location: Tuple[int, int], direction: Tuple[int, int]) -> bool:
            # Extract piece color and type
            piece_color = piece[0]
            piece_type = piece[1]
            king_r, king_c = king_location
            piece_r, piece_c = piece_location

            # Check if the direction vector matches the piece type's movement capabilities
            is_diagonal = direction in [(1, 1), (-1, -1), (1, -1), (-1, 1)]
            is_straight = direction in [(1, 0), (-1, 0), (0, 1), (0, -1)]

            if piece_type == 'R' and is_straight:
                return True
            if piece_type == 'B' and is_diagonal:
                return True
            if piece_type == 'Q' and (is_straight or is_diagonal):
                return True
            if piece_type == 'P' and is_diagonal:
                # Check if the pawn is attacking towards the king along this diagonal
                # Determine pawn's attack direction based on its color
                if piece_color == 'w': # White pawn attacks towards smaller row numbers
                    attack_dr = -1
                else: # Black pawn attacks towards larger row numbers
                    attack_dr = 1
                # Check if the direction from pawn to king matches its attack direction
                # direction[0] is dr from king to piece, so -direction[0] is dr from piece to king
                # Also check the column direction matches the pawn's diagonal attack
                pawn_attack_dc = piece_c - king_c # dc from king to piece
                # Ensure the pawn is actually on a diagonal that could attack the king
                return -direction[0] == attack_dr and direction[1] == pawn_attack_dc
            
            # Kings cannot pin
            # Knights check separately and don't pin along lines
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
            dr, dc = king_row + direction[0], king_col + direction[1]
            while self.in_board(dr, dc):
                piece = self.board[dr][dc]
                if piece[0] == ally and piece[1] != 'K':
                    if not possible_pin:
                        possible_pin = (dr, dc, direction[0], direction[1])
                    else:
                        break  # Second allied piece, can't pin or check
                elif piece[0] == enemy:
                    if can_attack_king(piece, (dr, dc), (king_row, king_col), direction):
                        if not possible_pin:
                            in_check = True
                            checks.append((dr, dc, direction[0], direction[1]))
                            break
                        else:
                            pins.append(possible_pin)
                            break
                    else:
                        break  # Enemy piece not attacking in this direction
                else:  # Empty square
                    pass  # Continue searching in this direction
                dr += direction[0]
                dc += direction[1]

        knight_moves = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
        for move in knight_moves:
            dr, dc = king_row + move[0], king_col + move[1]
            if self.in_board(dr, dc):
                piece = self.board[dr][dc]
                if piece[0] == enemy and piece[1] == 'N':
                    in_check = True
                    checks.append((dr, dc, move[0], move[1]))

        return in_check, pins, checks


    def king_in_check(self) -> bool:
        if self.whiteToMove:
            return self.square_under_attack(self.white_king_position[0], self.white_king_position[1])
        else:
            return self.square_under_attack(self.black_king_position[0], self.black_king_position[1])


    def square_under_attack(self, r, c, checking_castling=False) -> bool:
        """
        Determine if a given square is under attack by any opponent piece
        If checking_castling is True, we use a different approach to avoid recursion
        """
        # Determine the attacking color based on the original turn
        original_white_to_move = self.whiteToMove
        attacking_color = 'b' if original_white_to_move else 'w'  # Correct: based on original turn

        # Switch perspective to the attacker to potentially use their move generation
        self.whiteToMove = not original_white_to_move

        is_attacked = False  # Variable to store result

        # If checking during castling evaluation, use direct piece checks instead of full move generation
        if checking_castling:
            # Check pawn attacks
            if not original_white_to_move:  # If it was black's turn, check white pawn attacks
                # White pawns attack upwards diagonally
                if r + 1 <= 7:
                    if c - 1 >= 0 and self.board[r+1][c-1] == 'wP': is_attacked = True
                    if not is_attacked and c + 1 <= 7 and self.board[r+1][c+1] == 'wP': is_attacked = True
            else:  # If it was white's turn, check black pawn attacks
                # Black pawns attack downwards diagonally
                if r - 1 >= 0:
                    if c - 1 >= 0 and self.board[r-1][c-1] == 'bP': is_attacked = True
                    if not is_attacked and c + 1 <= 7 and self.board[r-1][c+1] == 'bP': is_attacked = True

            # Check knight attacks
            if not is_attacked:
                knight_moves = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
                for move in knight_moves:
                    dr, dc = r + move[0], c + move[1]
                    if 0 <= dr <= 7 and 0 <= dc <= 7 and self.board[dr][dc] == f'{attacking_color}N':
                        is_attacked = True
                        break

            # Check king proximity (king cannot be adjacent to king)
            # Kings cannot attack squares needed for castling, but check anyway for completeness
            if not is_attacked:
                king_moves = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))
                for move in king_moves:
                    dr, dc = r + move[0], c + move[1]
                    if 0 <= dr <= 7 and 0 <= dc <= 7 and self.board[dr][dc] == f'{attacking_color}K':
                        is_attacked = True
                        break

            # Check rook/queen attacks (horizontal and vertical)
            if not is_attacked:
                rook_directions = ((0, 1), (1, 0), (0, -1), (-1, 0))
                for direction in rook_directions:
                    dr, dc = r, c
                    while True:
                        dr += direction[0]
                        dc += direction[1]
                        if not (0 <= dr <= 7 and 0 <= dc <= 7): break
                        piece = self.board[dr][dc]
                        if piece == '--': continue
                        if piece[0] == attacking_color and (piece[1] == 'R' or piece[1] == 'Q'):
                            is_attacked = True
                            break
                        break  # Blocked by some piece (either friendly or non-attacking enemy)
                    if is_attacked: break

            # Check bishop/queen attacks (diagonals)
            if not is_attacked:
                bishop_directions = ((1, 1), (1, -1), (-1, 1), (-1, -1))
                for direction in bishop_directions:
                    dr, dc = r, c
                    while True:
                        dr += direction[0]
                        dc += direction[1]
                        if not (0 <= dr <= 7 and 0 <= dc <= 7): break
                        piece = self.board[dr][dc]
                        if piece == '--': continue
                        if piece[0] == attacking_color and (piece[1] == 'B' or piece[1] == 'Q'):
                            is_attacked = True
                            break
                        break  # Blocked by some piece
                    if is_attacked: break

            # Restore perspective before returning
            self.whiteToMove = original_white_to_move
            return is_attacked  # Return the result
        else:
            # Original method for non-castling checks (e.g., checking if a king move is legal)
            opponent_moves = self.get_all_possible_moves()  # Gets moves for the attacker (correct due to flipped state)

            # Check if any opponent move attacks the square
            for move in opponent_moves:
                if move.end_row == r and move.end_col == c:
                    is_attacked = True
                    break

            # Restore perspective before returning
            self.whiteToMove = original_white_to_move
            return is_attacked  # Return the result


    def get_all_possible_moves(self) -> List:
        moves = []
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece != "--":  # Only process non-empty squares
                    player = piece[0]  # First character is the color
                    piece_type = piece[1]  # Second character is the piece type
                    if (player == 'w' and self.whiteToMove) or (player == 'b' and not self.whiteToMove):
                        self.get_moves_functions[piece_type](r, c, moves)

        return moves


    def get_pawn_moves(self, r, c, moves) -> None:

        piece_pinned = False
        pin_direction = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piece_pinned = True
                pin_direction = (self.pins[i][2], self.pins[i][3])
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
                elif (r-1, c-1) == self.enpassant_square:
                    moves.append(Move((r, c), (r-1, c-1), self.board, enpassantPossible=True))

            if c+1 <= 7 and ((not piece_pinned) or pin_direction == (-1, 1)):
                if self.board[r-1][c+1][0] == 'b':
                    moves.append(Move((r, c), (r-1, c+1), self.board))
                elif (r-1, c+1) == self.enpassant_square:
                    moves.append(Move((r, c), (r-1, c+1), self.board, enpassantPossible=True))

        else:
            if self.board[r+1][c] == '--' and ((not piece_pinned) or pin_direction == (1, 0)):
                moves.append(Move((r, c), (r+1, c), self.board))
                if r == 1 and self.board[r+2][c] == '--':
                    moves.append(Move((r, c), (r+2, c), self.board))

            if c-1 >= 0 and ((not piece_pinned) or pin_direction == (1, -1)):
                if self.board[r+1][c-1][0] == 'w':
                    moves.append(Move((r, c), (r+1, c-1), self.board))
                elif (r+1, c-1) == self.enpassant_square:
                    moves.append(Move((r, c), (r+1, c-1), self.board, enpassantPossible=True))

            if c+1 <= 7 and ((not piece_pinned) or pin_direction == (1, 1)):
                if self.board[r+1][c+1][0] == 'w':
                    moves.append(Move((r, c), (r+1, c+1), self.board))
                elif (r+1, c+1) == self.enpassant_square:
                    moves.append(Move((r, c), (r+1, c+1), self.board, enpassantPossible=True))

    def get_knight_moves(self, r, c, moves) -> None:

        piece_pinned = False
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piece_pinned = True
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
                    piece = self.board[r][c]
                    piece_captured = self.board[dr][dc]
                    self.board[r][c] = '--'
                    self.board[dr][dc] = piece
                    if self.whiteToMove:
                        self.white_king_position = (dr, dc)
                    else:
                        self.black_king_position = (dr, dc)

                    # Check if the king would be in check after the move
                    in_check = self.square_under_attack(dr, dc, checking_castling=True)

                    # Restore the original position
                    self.board[r][c] = piece
                    self.board[dr][dc] = piece_captured
                    if self.whiteToMove:
                        self.white_king_position = (r, c)
                    else:
                        self.black_king_position = (r, c)
                    
                    # If the king is not in check, the move is valid
                    if not in_check:
                        moves.append(Move((r, c), (dr, dc), self.board))
        
        # Check for castling moves
        self.get_castle_moves(r, c, moves, opponent)


    def get_castle_moves(self, r, c, moves, opponent):
        """Generate all valid castling moves for the king at position (r, c)"""
        # Debug statement to show we're entering the castling code
        print(f"Checking castling for {'white' if self.whiteToMove else 'black'} king at ({r}, {c})")
        
        # Debug castling rights
        if self.whiteToMove:
            print(f"White castling rights: kingside={self.current_castling_rights.wks}, queenside={self.current_castling_rights.wqs}")
        else:
            print(f"Black castling rights: kingside={self.current_castling_rights.bks}, queenside={self.current_castling_rights.bqs}")
        
        # Cannot castle while in check
        king_in_check = self.square_under_attack(r, c, checking_castling=True)
        print(f"King in check: {king_in_check}")
        if king_in_check:
            return
            
        # Kingside castling
        if (self.whiteToMove and self.current_castling_rights.wks) or (not self.whiteToMove and self.current_castling_rights.bks):
            self.get_kingside_castle_moves(r, c, moves, opponent)
            
        # Queenside castling
        if (self.whiteToMove and self.current_castling_rights.wqs) or (not self.whiteToMove and self.current_castling_rights.bqs):
            self.get_queenside_castle_moves(r, c, moves, opponent)
            
    def get_kingside_castle_moves(self, r, c, moves, opponent):
        # Check if squares between king and rook are empty
        squares_empty = self.board[r][c+1] == '--' and self.board[r][c+2] == '--'
        print(f"Kingside castle - squares empty: {squares_empty}")
        
        if squares_empty:
            # Check if the king would pass through or end up in check
            square1_safe = not self.square_under_attack(r, c+1, checking_castling=True)
            square2_safe = not self.square_under_attack(r, c+2, checking_castling=True)
            print(f"Kingside squares safe: {square1_safe} and {square2_safe}")
            
            if square1_safe and square2_safe:
                # Check if kingside rook is present
                rook_present = self.board[r][7][1] == 'R' and self.board[r][7][0] == ('w' if self.whiteToMove else 'b')
                print(f"Kingside rook present: {rook_present}, piece at h1/h8: {self.board[r][7]}")
                
                if rook_present:
                    print(f"Adding kingside castle move for {'white' if self.whiteToMove else 'black'}")
                    moves.append(Move((r, c), (r, c+2), self.board, is_castle_move=True))
                
    def get_queenside_castle_moves(self, r, c, moves, opponent):
        # Check if squares between king and rook are empty
        squares_empty = self.board[r][c-1] == '--' and self.board[r][c-2] == '--' and self.board[r][c-3] == '--'
        print(f"Queenside castle - squares empty: {squares_empty}")
        
        if squares_empty:
            # Check if the king would pass through or end up in check
            square1_safe = not self.square_under_attack(r, c-1, checking_castling=True)
            square2_safe = not self.square_under_attack(r, c-2, checking_castling=True)
            print(f"Queenside squares safe: {square1_safe} and {square2_safe}")
            
            if square1_safe and square2_safe:
                # Check if queenside rook is present
                rook_present = self.board[r][0][1] == 'R' and self.board[r][0][0] == ('w' if self.whiteToMove else 'b')
                print(f"Queenside rook present: {rook_present}, piece at a1/a8: {self.board[r][0]}")
                
                if rook_present:
                    print(f"Adding queenside castle move for {'white' if self.whiteToMove else 'black'}")
                    moves.append(Move((r, c), (r, c-2), self.board, is_castle_move=True))


    def get_queen_moves(self, r, c, moves) -> None:
        self.get_rook_moves(r, c, moves)
        self.get_bishop_moves(r, c, moves)
