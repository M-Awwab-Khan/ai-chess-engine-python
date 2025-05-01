"""
Main driver file.
Handling user input.
Displaying current GameStatus object.
"""
import pygame as p
import ChessEngine
import sys
from typing import List, Dict, Optional, Tuple
from Move import Move

BOARD_WIDTH = BOARD_HEIGHT = 512
DIMENSION = 8
SQUARE_SIZE = BOARD_HEIGHT // DIMENSION
MAX_FPS = 15
IMAGES: Dict[str, p.Surface] = {}
colors = [p.Color("white"), p.Color("gray")]

def loadImages() -> None:
    """
    Initialize a global directory of images.
    This will be called exactly once in the main.
    """
    pieces: List[str] = ['wP', 'wR', 'wN', 'wB', 'wK', 'wQ', 'bP', 'bR', 'bN', 'bB', 'bK', 'bQ']
    for piece in pieces:
        IMAGES[piece] = p.transform.smoothscale(p.image.load("images/" + piece + ".png"), (SQUARE_SIZE, SQUARE_SIZE))


def drawBoard(screen: p.Surface) -> None:
    """
    Draw the squares on the board.
    The top left square is always light.
    """
    screen.blit(p.image.load("images/" + "chess_board" + ".png"), p.Rect(0, 0, BOARD_WIDTH, BOARD_HEIGHT))

def drawPieces(screen: p.Surface, board: List[List[str]]) -> None:
    """
    Draw the pieces on the board using the current game_state.board
    """
    for row in range(DIMENSION):
        for column in range(DIMENSION):
            piece: str = board[row][column]
            if piece != "--":
                screen.blit(IMAGES[piece], p.Rect(column * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

def drawHighlightSquares(screen: p.Surface, game_state: ChessEngine.GameState, valid_moves: List[Move], square_selected: Tuple[int, int]) -> None:
    """
    Highlight the selected square and possible moves for the selected piece
    """
    if square_selected:
        r, c = square_selected
        # Highlight selected square
        if game_state.board[r][c][0] == ('w' if game_state.whiteToMove else 'b'):  # Make sure it's that player's turn
            # Create a transparent surface for highlighting
            highlight_surface = p.Surface((SQUARE_SIZE, SQUARE_SIZE))
            highlight_surface.set_alpha(100)  # Transparency value (0-255)
            highlight_surface.fill(p.Color('blue'))
            screen.blit(highlight_surface, (c * SQUARE_SIZE, r * SQUARE_SIZE))
            
            # Highlight valid moves
            highlight_surface.fill(p.Color('yellow'))
            for move in valid_moves:
                if move.start_row == r and move.start_col == c:
                    screen.blit(highlight_surface, (move.end_col * SQUARE_SIZE, move.end_row * SQUARE_SIZE))

def drawGameState(screen: p.Surface, game_state: ChessEngine.GameState, valid_moves: List[Move], square_selected: Tuple[int, int]):
    """
    Responsible for all the graphics within current game state.
    """
    drawBoard(screen)  # draw squares on the board
    drawHighlightSquares(screen, game_state, valid_moves, square_selected)  # highlight squares
    drawPieces(screen, game_state.board)  # draw pieces on top of those squares

def main() -> None:
    """
    The main driver for our code.
    This will handle user input and updating the graphics.
    """
    p.init()
    print("Starting chess game - Debug Mode")
    screen = p.display.set_mode((BOARD_WIDTH, BOARD_HEIGHT))
    clock = p.time.Clock()
    screen.fill(p.Color("white"))
    game_state = ChessEngine.GameState()
    valid_moves = game_state.get_valid_moves()
    move_made = False
    loadImages()  # do this only once before while loop
    square_selected: Tuple[int, int] = tuple()
    player_clicks: List[Tuple[int, int]] = []

    running: bool = True
    while running:
        for e in p.event.get():
            if e.type == p.QUIT:
                p.quit()
                sys.exit()

            elif e.type == p.MOUSEBUTTONDOWN:
                location: Tuple[int, int] = p.mouse.get_pos()
                col, row = location[0] // SQUARE_SIZE, location[1] // SQUARE_SIZE

                if square_selected == (row, col):
                    square_selected = tuple()
                    player_clicks = []

                else:
                    square_selected = (row, col)
                    player_clicks.append(square_selected)
                if len(player_clicks) == 2:
                    move = Move(player_clicks[0], player_clicks[1], game_state.board)
                    print(move.get_chess_notation())
                    
                    # Find a matching move in valid_moves
                    move_found = False
                    for valid_move in valid_moves:
                        if (move.start_row == valid_move.start_row and 
                            move.start_col == valid_move.start_col and
                            move.end_row == valid_move.end_row and 
                            move.end_col == valid_move.end_col):
                            # Use the valid move instead of the created move (for proper castling flag)
                            game_state.make_move(valid_move)
                            move_made = True
                            move_found = True
                            square_selected = tuple()
                            player_clicks = []
                            break
                    
                    if not move_found:
                        player_clicks = [square_selected]
            elif e.type == p.KEYDOWN:
                if e.key == p.K_z:
                    game_state.undo_move()
                    move_made = True

        if move_made:
            valid_moves = game_state.get_valid_moves()
            move_made = False


        drawGameState(screen, game_state, valid_moves, square_selected)
        clock.tick(MAX_FPS)
        p.display.flip()



if __name__ == "__main__":
    main()
