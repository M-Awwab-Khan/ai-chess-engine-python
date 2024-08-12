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
    # global colors
    # colors = [p.Color("white"), p.Color("gray")]
    # for row in range(DIMENSION):
    #     for column in range(DIMENSION):
    #         color = colors[((row + column) % 2)]
    #         p.draw.rect(screen, color, p.Rect(column * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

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

def drawGameState(screen: p.Surface, game_state: ChessEngine.GameState):
    """
    Responsible for all the graphics within current game state.
    """
    drawBoard(screen)  # draw squares on the board
    drawPieces(screen, game_state.board)  # draw pieces on top of those squares

def main() -> None:
    """
    The main driver for our code.
    This will handle user input and updating the graphics.
    """
    p.init()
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
                    move: ChessEngine.Move = ChessEngine.Move(player_clicks[0], player_clicks[1], game_state.board)
                    print(move.get_chess_notation())
                    for i in range(len(valid_moves)):
                        if move == valid_moves[i]:
                            game_state.make_move(valid_moves[i])
                            move_made = True
                            square_selected = tuple()
                            player_clicks = []
                    if not move_made:
                        player_clicks = [square_selected]
            elif e.type == p.KEYDOWN:
                if e.key == p.K_z:
                    game_state.undo_move()
                    move_made = True

        if move_made:
            valid_moves = game_state.get_valid_moves()
            move_made = False


        drawGameState(screen, game_state)
        clock.tick(MAX_FPS)
        p.display.flip()



if __name__ == "__main__":
    main()
