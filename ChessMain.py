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
MAX_FPS = 30  # Increased from 15 to make animations smoother
ANIMATION_SPEED = 8  # Frames per animation (higher = faster)
IMAGES: Dict[str, p.Surface] = {}
colors = [p.Color("white"), p.Color("gray")]

# Store button rects for click detection
end_game_buttons = {}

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

def drawPieces(screen: p.Surface, board: List[List[str]], animated_piece=None) -> None:
    """
    Draw the pieces on the board using the current game_state.board
    If a piece is being animated, skip drawing it at its original position
    """
    for row in range(DIMENSION):
        for column in range(DIMENSION):
            piece: str = board[row][column]
            # Skip drawing the piece that's being animated
            if piece != "--" and (animated_piece is None or (row, column) != (animated_piece["start_row"], animated_piece["start_col"])):
                screen.blit(IMAGES[piece], p.Rect(column * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

def drawAnimatedPiece(screen: p.Surface, animated_piece) -> None:
    """
    Draw a piece that is currently being animated between two squares
    """
    if animated_piece is None:
        return
        
    piece = animated_piece["piece"]
    progress = animated_piece["progress"]  # 0.0 to 1.0
    
    # Calculate interpolated position
    start_row, start_col = animated_piece["start_row"], animated_piece["start_col"]
    end_row, end_col = animated_piece["end_row"], animated_piece["end_col"]
    
    # Convert board positions to pixel coordinates
    start_x = start_col * SQUARE_SIZE
    start_y = start_row * SQUARE_SIZE
    end_x = end_col * SQUARE_SIZE
    end_y = end_row * SQUARE_SIZE
    
    # Linear interpolation between start and end positions
    current_x = start_x + (end_x - start_x) * progress
    current_y = start_y + (end_y - start_y) * progress
    
    # Draw the moving piece
    screen.blit(IMAGES[piece], p.Rect(current_x, current_y, SQUARE_SIZE, SQUARE_SIZE))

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

def drawGameState(screen: p.Surface, game_state: ChessEngine.GameState, valid_moves: List[Move], 
                  square_selected: Tuple[int, int], animated_piece=None):
    """
    Responsible for all the graphics within current game state.
    """
    drawBoard(screen)  # draw squares on the board
    drawHighlightSquares(screen, game_state, valid_moves, square_selected)  # highlight squares
    drawPieces(screen, game_state.board, animated_piece)  # draw static pieces
    
    # Draw the animated piece on top if there is one
    if animated_piece:
        drawAnimatedPiece(screen, animated_piece)

def drawEndGameScreen(screen: p.Surface, game_state: ChessEngine.GameState):
    """
    Draws the checkmate or stalemate screen with options.
    """
    global end_game_buttons # Use global dict to store button rects

    # Clear the buttons dictionary to prevent stale data
    end_game_buttons.clear()

    # Add debug print to confirm function is being called
    print(f"Drawing end game screen. Checkmate: {game_state.checkmate}, Stalemate: {game_state.stalemate}")

    # Semi-transparent overlay
    overlay = p.Surface((BOARD_WIDTH, BOARD_HEIGHT))
    overlay.set_alpha(200) # More opaque
    overlay.fill(p.Color('black'))
    screen.blit(overlay, (0, 0))

    # Font setup - Use default font (None) to ensure availability
    font = p.font.SysFont(None, 50) # Use default font, size 50
    button_font = p.font.SysFont(None, 30) # Use default font, size 30

    # Determine text
    if game_state.checkmate:
        winner = "Black" if game_state.whiteToMove else "White"
        text = f"Checkmate! {winner} wins."
    elif game_state.stalemate:
        text = "Stalemate! Draw."
    else:
        text = "Game Over" # Fallback text

    # Render and center text
    text_surface = font.render(text, True, p.Color('white'))
    text_rect = text_surface.get_rect(center=(BOARD_WIDTH//2, BOARD_HEIGHT//2 - 50))
    screen.blit(text_surface, text_rect)

    # Button properties - FIXED positioning to be inside the visible area
    button_width = 200
    button_height = 50
    button_padding = 20
    button_y = min(text_rect.bottom + 30, BOARD_HEIGHT - 70)  # Ensure buttons are visible

    # --- Undo Button ---
    # Draw a very visible button with border
    undo_rect = p.Rect(
        BOARD_WIDTH // 2 - button_width - button_padding // 2,
        button_y, button_width, button_height
    )
    # Draw button with border
    p.draw.rect(screen, p.Color('white'), undo_rect)
    p.draw.rect(screen, p.Color('black'), undo_rect, 2)  # 2 pixel border
    
    # Draw button text
    undo_text = button_font.render("Undo Last Move", True, p.Color('black'))
    # Center text in button
    undo_text_rect = undo_text.get_rect(center=undo_rect.center)
    screen.blit(undo_text, undo_text_rect)
    
    # Store button rect for click detection
    end_game_buttons['undo'] = undo_rect
    print(f"Undo button rect: {undo_rect}")

    # --- End Game Button ---
    end_rect = p.Rect(
        BOARD_WIDTH // 2 + button_padding // 2,
        button_y, button_width, button_height
    )
    # Draw button with border
    p.draw.rect(screen, p.Color('white'), end_rect)
    p.draw.rect(screen, p.Color('black'), end_rect, 2)  # 2 pixel border
    
    # Draw button text
    end_text = button_font.render("End Game", True, p.Color('black'))
    # Center text in button
    end_text_rect = end_text.get_rect(center=end_rect.center)
    screen.blit(end_text, end_text_rect)
    
    # Store button rect for click detection
    end_game_buttons['end'] = end_rect
    print(f"End button rect: {end_rect}")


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
    game_over = False # Flag for game end state
    already_printed_game_over = False # Flag to prevent repeated printing
    
    # Animation state
    animated_piece = None
    move_to_animate = None

    running: bool = True
    while running:
        for e in p.event.get():
            if e.type == p.QUIT:
                running = False # Allow quitting anytime

            elif e.type == p.MOUSEBUTTONDOWN and animated_piece is None:  # Only handle clicks when not animating
                location: Tuple[int, int] = p.mouse.get_pos()
                
                if game_over:
                    # Handle clicks on end-game buttons
                    if 'undo' in end_game_buttons and end_game_buttons['undo'].collidepoint(location):
                        game_state.undo_move()
                        # Reset game over state after undo
                        game_state.checkmate = False
                        game_state.stalemate = False
                        game_over = False
                        already_printed_game_over = False
                        move_made = True # Recalculate moves
                        square_selected = tuple()
                        player_clicks = []
                        print("Undoing last move...")
                    elif 'end' in end_game_buttons and end_game_buttons['end'].collidepoint(location):
                        running = False
                        print("Ending game...")
                else:
                    # Regular game input handling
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
                        
                        move_found = False
                        for valid_move in valid_moves:
                            if (move.start_row == valid_move.start_row and 
                                move.start_col == valid_move.start_col and
                                move.end_row == valid_move.end_row and 
                                move.end_col == valid_move.end_col):
                                
                                # Set up animation for this move
                                animated_piece = {
                                    "piece": game_state.board[valid_move.start_row][valid_move.start_col],
                                    "start_row": valid_move.start_row,
                                    "start_col": valid_move.start_col,
                                    "end_row": valid_move.end_row,
                                    "end_col": valid_move.end_col,
                                    "progress": 0.0
                                }
                                move_to_animate = valid_move
                                move_found = True
                                square_selected = tuple()
                                player_clicks = []
                                break
                        
                        if not move_found:
                            player_clicks = [square_selected] # Keep last click if move invalid

            elif e.type == p.KEYDOWN and animated_piece is None:  # Only handle keyboard when not animating
                if e.key == p.K_z and not game_over: # Allow undo only if game not over
                    game_state.undo_move()
                    move_made = True
                    # Ensure game over flags are reset if undoing from a non-game-over state
                    game_state.checkmate = False
                    game_state.stalemate = False
                    game_over = False 
                    already_printed_game_over = False

        # Handle animation
        if animated_piece is not None:
            animated_piece["progress"] += 1.0 / ANIMATION_SPEED
            
            # Check if animation is complete
            if animated_piece["progress"] >= 1.0:
                # Apply the move once animation is complete
                game_state.make_move(move_to_animate)
                animated_piece = None
                move_to_animate = None
                move_made = True  # Trigger move processing

        if move_made:
            valid_moves = game_state.get_valid_moves()
            # Check for checkmate/stalemate AFTER generating new moves
            if len(valid_moves) == 0:
                 if game_state.in_check:
                     game_state.checkmate = True
                     game_over = True
                     if not already_printed_game_over:
                         print("Checkmate!")
                         already_printed_game_over = True
                 else:
                     game_state.stalemate = True
                     game_over = True
                     if not already_printed_game_over:
                         print("Stalemate!")
                         already_printed_game_over = True
            else: # Reset flags if game is not over
                 game_state.checkmate = False
                 game_state.stalemate = False
                 game_over = False
                 already_printed_game_over = False

            move_made = False

        # Draw the game state
        drawGameState(screen, game_state, valid_moves, square_selected, animated_piece)

        # Draw end game screen if game is over
        if game_over:
            # Only call drawEndGameScreen when needed, not every frame
            if not already_printed_game_over or p.time.get_ticks() % 30 == 0:  # Limit redraws
                drawEndGameScreen(screen, game_state)
                already_printed_game_over = True

        clock.tick(MAX_FPS)
        p.display.flip()

    p.quit() # Quit pygame outside the loop
    sys.exit()


if __name__ == "__main__":
    main()

