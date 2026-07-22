"""
Tic-Tac-Toe — Python + Pygame
University Project

Features:
- 3x3 board with clean UI
- Two-player mode (X vs O)
- Player vs Computer mode (simple AI: win > block > center > corner > random)
- Turn alternation
- Win / Draw detection with highlighted winning line
- Restart / New Game button
- Main menu to choose game mode
"""

import pygame
import sys
import random

# ----------------------------- Setup -----------------------------
pygame.init()

WIDTH, HEIGHT = 600, 700
BOARD_SIZE = 600
CELL_SIZE = BOARD_SIZE // 3
LINE_WIDTH = 6
FOOTER_HEIGHT = HEIGHT - BOARD_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tic-Tac-Toe")
clock = pygame.time.Clock()

# Colors
BG_COLOR = (28, 30, 38)
BOARD_COLOR = (40, 44, 56)
LINE_COLOR = (90, 95, 115)
X_COLOR = (238, 90, 90)
O_COLOR = (90, 170, 238)
TEXT_COLOR = (235, 235, 240)
WIN_LINE_COLOR = (250, 210, 90)
BUTTON_COLOR = (66, 133, 244)
BUTTON_HOVER = (90, 150, 255)
MENU_BG = (28, 30, 38)

FONT_LARGE = pygame.font.SysFont("arial", 54, bold=True)
FONT_MED = pygame.font.SysFont("arial", 36, bold=True)
FONT_SMALL = pygame.font.SysFont("arial", 26)

# ----------------------------- Game State -----------------------------
def new_board():
    return [""] * 9

board = new_board()
current_player = "X"
game_mode = None          # "PVP" or "PVC"
game_state = "MENU"       # "MENU", "PLAYING", "GAME_OVER"
winner = None              # "X", "O", "DRAW", or None
winning_combo = None

WIN_COMBOS = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # cols
    (0, 4, 8), (2, 4, 6)               # diagonals
]

# ----------------------------- Helpers -----------------------------
def check_winner(b):
    """Return (winner_symbol, combo) or (None, None) or ('DRAW', None)."""
    for combo in WIN_COMBOS:
        a, c, d = combo
        if b[a] != "" and b[a] == b[c] == b[d]:
            return b[a], combo
    if "" not in b:
        return "DRAW", None
    return None, None


def available_moves(b):
    return [i for i, v in enumerate(b) if v == ""]


def computer_move(b, comp_symbol, human_symbol):
    """Simple heuristic AI: win, block, center, corner, random."""
    # 1. Try to win
    for move in available_moves(b):
        temp = b[:]
        temp[move] = comp_symbol
        if check_winner(temp)[0] == comp_symbol:
            return move
    # 2. Block opponent's win
    for move in available_moves(b):
        temp = b[:]
        temp[move] = human_symbol
        if check_winner(temp)[0] == human_symbol:
            return move
    # 3. Take center
    if 4 in available_moves(b):
        return 4
    # 4. Take a corner
    corners = [c for c in (0, 2, 6, 8) if c in available_moves(b)]
    if corners:
        return random.choice(corners)
    # 5. Random remaining
    return random.choice(available_moves(b))


def reset_game():
    global board, current_player, game_state, winner, winning_combo
    board = new_board()
    current_player = "X"
    game_state = "PLAYING"
    winner = None
    winning_combo = None


# ----------------------------- Drawing -----------------------------
def draw_menu():
    screen.fill(MENU_BG)
    title = FONT_LARGE.render("Tic-Tac-Toe", True, TEXT_COLOR)
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 160)))

    subtitle = FONT_SMALL.render("Choose a game mode", True, (170, 175, 190))
    screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 220)))

    mouse_pos = pygame.mouse.get_pos()
    buttons = []

    pvp_rect = pygame.Rect(WIDTH // 2 - 150, 300, 300, 70)
    pvc_rect = pygame.Rect(WIDTH // 2 - 150, 400, 300, 70)

    for rect, label in [(pvp_rect, "2 Player (X vs O)"), (pvc_rect, "Player vs Computer")]:
        color = BUTTON_HOVER if rect.collidepoint(mouse_pos) else BUTTON_COLOR
        pygame.draw.rect(screen, color, rect, border_radius=12)
        text = FONT_SMALL.render(label, True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=rect.center))
        buttons.append(rect)

    return pvp_rect, pvc_rect


def draw_board():
    screen.fill(BG_COLOR)
    pygame.draw.rect(screen, BOARD_COLOR, (0, 0, BOARD_SIZE, BOARD_SIZE))

    # grid lines
    for i in range(1, 3):
        pygame.draw.line(screen, LINE_COLOR, (i * CELL_SIZE, 0), (i * CELL_SIZE, BOARD_SIZE), LINE_WIDTH)
        pygame.draw.line(screen, LINE_COLOR, (0, i * CELL_SIZE), (BOARD_SIZE, i * CELL_SIZE), LINE_WIDTH)

    # marks
    for i, val in enumerate(board):
        row, col = divmod(i, 3)
        cx = col * CELL_SIZE + CELL_SIZE // 2
        cy = row * CELL_SIZE + CELL_SIZE // 2
        if val == "X":
            offset = CELL_SIZE // 4
            pygame.draw.line(screen, X_COLOR, (cx - offset, cy - offset), (cx + offset, cy + offset), 10)
            pygame.draw.line(screen, X_COLOR, (cx + offset, cy - offset), (cx - offset, cy + offset), 10)
        elif val == "O":
            pygame.draw.circle(screen, O_COLOR, (cx, cy), CELL_SIZE // 4, 10)

    # winning line highlight
    if winning_combo:
        a, _, c = winning_combo
        ra, ca = divmod(a, 3)
        rc, cc = divmod(c, 3)
        start = (ca * CELL_SIZE + CELL_SIZE // 2, ra * CELL_SIZE + CELL_SIZE // 2)
        end = (cc * CELL_SIZE + CELL_SIZE // 2, rc * CELL_SIZE + CELL_SIZE // 2)
        pygame.draw.line(screen, WIN_LINE_COLOR, start, end, 10)

    draw_footer()


def draw_footer():
    pygame.draw.rect(screen, MENU_BG, (0, BOARD_SIZE, WIDTH, FOOTER_HEIGHT))

    if game_state == "PLAYING":
        mode_text = "2 Player" if game_mode == "PVP" else "vs Computer"
        msg = f"{mode_text}  —  Turn: {current_player}"
        color = X_COLOR if current_player == "X" else O_COLOR
    elif game_state == "GAME_OVER":
        if winner == "DRAW":
            msg = "It's a Draw!"
            color = TEXT_COLOR
        else:
            msg = f"Player {winner} Wins!"
            color = X_COLOR if winner == "X" else O_COLOR
    else:
        msg = ""
        color = TEXT_COLOR

    if msg:
        text = FONT_MED.render(msg, True, color)
        screen.blit(text, text.get_rect(center=(WIDTH // 2, BOARD_SIZE + 35)))

    # Buttons
    mouse_pos = pygame.mouse.get_pos()
    restart_rect = pygame.Rect(WIDTH // 2 - 190, BOARD_SIZE + 60, 180, 45)
    menu_rect = pygame.Rect(WIDTH // 2 + 10, BOARD_SIZE + 60, 180, 45)

    for rect, label in [(restart_rect, "Restart"), (menu_rect, "Main Menu")]:
        color_btn = BUTTON_HOVER if rect.collidepoint(mouse_pos) else BUTTON_COLOR
        pygame.draw.rect(screen, color_btn, rect, border_radius=10)
        text = FONT_SMALL.render(label, True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=rect.center))

    return restart_rect, menu_rect


# ----------------------------- Main Loop -----------------------------
def handle_cell_click(pos):
    global current_player, game_state, winner, winning_combo

    x, y = pos
    if y >= BOARD_SIZE:
        return
    col = x // CELL_SIZE
    row = y // CELL_SIZE
    idx = row * 3 + col

    if board[idx] != "" or game_state != "PLAYING":
        return

    board[idx] = current_player
    result, combo = check_winner(board)
    if result:
        winner = result
        winning_combo = combo
        game_state = "GAME_OVER"
        return

    current_player = "O" if current_player == "X" else "X"

    # Computer's turn
    if game_mode == "PVC" and current_player == "O" and game_state == "PLAYING":
        pygame.display.flip()
        pygame.time.delay(350)  # small delay so the move feels natural
        move = computer_move(board, "O", "X")
        board[move] = "O"
        result, combo = check_winner(board)
        if result:
            winner = result
            winning_combo = combo
            game_state = "GAME_OVER"
        else:
            current_player = "X"


def main():
    global game_mode, game_state

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()

                if game_state == "MENU":
                    pvp_rect, pvc_rect = draw_menu()
                    if pvp_rect.collidepoint(pos):
                        game_mode = "PVP"
                        reset_game()
                    elif pvc_rect.collidepoint(pos):
                        game_mode = "PVC"
                        reset_game()

                elif game_state in ("PLAYING", "GAME_OVER"):
                    restart_rect, menu_rect = draw_footer()
                    if restart_rect.collidepoint(pos):
                        reset_game()
                    elif menu_rect.collidepoint(pos):
                        game_state = "MENU"
                    elif game_state == "PLAYING":
                        handle_cell_click(pos)

        # Draw current frame
        if game_state == "MENU":
            draw_menu()
        else:
            draw_board()

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()