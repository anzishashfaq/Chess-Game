"""
CHESS - Pygame + python-chess Edition
Run: python 3_chess.py
Requires: pip install pygame python-chess

Controls: Click a piece then click destination square to move.
Legal moves are highlighted. Pawn promotion auto-promotes to Queen.
Press R to restart, U to undo, ESC to quit.
"""

import pygame
import sys

try:
    import chess
except ImportError:
    print("This game requires the 'python-chess' library.")
    print("Install it with: pip install python-chess")
    sys.exit(1)

pygame.init()

BOARD_SIZE = 640
SQ = BOARD_SIZE // 8
SIDEBAR = 260
WIDTH, HEIGHT = BOARD_SIZE + SIDEBAR, BOARD_SIZE

# ---------- Colors (Walnut & Gold theme) ----------
LIGHT_SQ = (240, 217, 181)
DARK_SQ = (140, 90, 60)
HIGHLIGHT = (100, 220, 130)
MOVE_DOT = (60, 60, 60)
LAST_MOVE = (240, 200, 90)
CHECK_COLOR = (230, 60, 60)
SIDEBAR_BG = (30, 24, 20)
SIDEBAR_ACCENT = (200, 160, 80)
TEXT_COLOR = (235, 225, 210)
SELECTED_COLOR = (90, 170, 250)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess")
clock = pygame.time.Clock()

font_piece = pygame.font.SysFont(
    "segoe ui symbol,dejavu sans,arial unicode ms,noto sans symbols2,freeserif",
    int(SQ * 0.72),
)
font_med = pygame.font.SysFont("georgia", 26, bold=True)
font_small = pygame.font.SysFont("georgia", 18)
font_coord = pygame.font.SysFont("georgia", 14, bold=True)

PIECE_UNICODE = {
    'P': '\u2659', 'N': '\u2658', 'B': '\u2657', 'R': '\u2656', 'Q': '\u2655', 'K': '\u2654',
    'p': '\u265F', 'n': '\u265E', 'b': '\u265D', 'r': '\u265C', 'q': '\u265B', 'k': '\u265A',
}


def square_to_xy(square, flipped=False):
    file = chess.square_file(square)
    rank = chess.square_rank(square)
    if flipped:
        col = 7 - file
        row = rank
    else:
        col = file
        row = 7 - rank
    return col * SQ, row * SQ


def xy_to_square(x, y, flipped=False):
    col = x // SQ
    row = y // SQ
    if flipped:
        file = 7 - col
        rank = row
    else:
        file = col
        rank = 7 - row
    if 0 <= file <= 7 and 0 <= rank <= 7:
        return chess.square(file, rank)
    return None


def draw_board(board, selected, legal_targets, last_move, flipped=False):
    for square in chess.SQUARES:
        x, y = square_to_xy(square, flipped)
        file = chess.square_file(square)
        rank = chess.square_rank(square)
        is_light = (file + rank) % 2 == 1
        color = LIGHT_SQ if is_light else DARK_SQ
        pygame.draw.rect(screen, color, (x, y, SQ, SQ))

        if last_move and square in (last_move.from_square, last_move.to_square):
            overlay = pygame.Surface((SQ, SQ), pygame.SRCALPHA)
            overlay.fill((*LAST_MOVE, 90))
            screen.blit(overlay, (x, y))

        if selected == square:
            overlay = pygame.Surface((SQ, SQ), pygame.SRCALPHA)
            overlay.fill((*SELECTED_COLOR, 130))
            screen.blit(overlay, (x, y))

    if board.is_check():
        king_sq = board.king(board.turn)
        if king_sq is not None:
            x, y = square_to_xy(king_sq, flipped)
            overlay = pygame.Surface((SQ, SQ), pygame.SRCALPHA)
            overlay.fill((*CHECK_COLOR, 130))
            screen.blit(overlay, (x, y))

    # legal move dots
    for sq in legal_targets:
        x, y = square_to_xy(sq, flipped)
        center = (x + SQ // 2, y + SQ // 2)
        if board.piece_at(sq):
            pygame.draw.circle(screen, MOVE_DOT, center, SQ // 2 - 4, 4)
        else:
            pygame.draw.circle(screen, MOVE_DOT, center, 10)

    # coordinates
    for i in range(8):
        f = 7 - i if flipped else i
        label = chess.FILE_NAMES[f]
        txt = font_coord.render(label, True, (90, 60, 40) if i % 2 == 0 else (200, 180, 150))
        screen.blit(txt, (i * SQ + 4, BOARD_SIZE - 18))
    for i in range(8):
        r = i if flipped else 7 - i
        label = str(r + 1)
        txt = font_coord.render(label, True, (90, 60, 40) if i % 2 == 0 else (200, 180, 150))
        screen.blit(txt, (4, i * SQ + 2))

    # pieces
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece:
            x, y = square_to_xy(square, flipped)
            symbol = PIECE_UNICODE[piece.symbol()]
            shadow = font_piece.render(symbol, True, (0, 0, 0))
            fill_color = (250, 250, 250) if piece.color == chess.WHITE else (25, 25, 25)
            text = font_piece.render(symbol, True, fill_color)
            rect = text.get_rect(center=(x + SQ // 2, y + SQ // 2))
            screen.blit(shadow, (rect.x + 2, rect.y + 2))
            screen.blit(text, rect)


def draw_sidebar(board, move_log, flipped):
    sx = BOARD_SIZE
    pygame.draw.rect(screen, SIDEBAR_BG, (sx, 0, SIDEBAR, HEIGHT))
    pygame.draw.line(screen, SIDEBAR_ACCENT, (sx, 0), (sx, HEIGHT), 3)

    title = font_med.render("CHESS", True, SIDEBAR_ACCENT)
    screen.blit(title, (sx + 20, 20))

    turn_str = "White to move" if board.turn == chess.WHITE else "Black to move"
    if board.is_checkmate():
        winner = "Black" if board.turn == chess.WHITE else "White"
        turn_str = f"Checkmate! {winner} wins"
    elif board.is_stalemate():
        turn_str = "Stalemate - Draw"
    elif board.is_insufficient_material():
        turn_str = "Draw - Insufficient material"
    elif board.is_check():
        turn_str += " (Check!)"

    turn_text = font_small.render(turn_str, True, TEXT_COLOR)
    screen.blit(turn_text, (sx + 20, 65))

    pygame.draw.line(screen, (70, 55, 45), (sx + 20, 100), (sx + SIDEBAR - 20, 100), 1)

    log_title = font_small.render("Move History", True, SIDEBAR_ACCENT)
    screen.blit(log_title, (sx + 20, 112))

    y = 140
    for i in range(0, len(move_log), 2):
        move_num = i // 2 + 1
        white_move = move_log[i] if i < len(move_log) else ""
        black_move = move_log[i + 1] if i + 1 < len(move_log) else ""
        line = f"{move_num}. {white_move}   {black_move}"
        txt = font_small.render(line, True, TEXT_COLOR)
        screen.blit(txt, (sx + 20, y))
        y += 24
        if y > HEIGHT - 90:
            break

    help_text = [
        "R - Restart",
        "U - Undo",
        "F - Flip board",
        "ESC - Quit",
    ]
    y = HEIGHT - 100
    for line in help_text:
        txt = font_coord.render(line, True, (160, 150, 140))
        screen.blit(txt, (sx + 20, y))
        y += 22


def main():
    board = chess.Board()
    selected = None
    legal_targets = []
    move_log = []
    last_move = None
    flipped = False
    running = True

    while running:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    board = chess.Board()
                    selected = None
                    legal_targets = []
                    move_log = []
                    last_move = None
                elif event.key == pygame.K_u:
                    if board.move_stack:
                        board.pop()
                        if move_log:
                            move_log.pop()
                        selected = None
                        legal_targets = []
                        last_move = board.peek() if board.move_stack else None
                elif event.key == pygame.K_f:
                    flipped = not flipped
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                if mx < BOARD_SIZE and not board.is_game_over():
                    sq = xy_to_square(mx, my, flipped)
                    if sq is None:
                        continue
                    if selected is None:
                        piece = board.piece_at(sq)
                        if piece and piece.color == board.turn:
                            selected = sq
                            legal_targets = [m.to_square for m in board.legal_moves if m.from_square == sq]
                    else:
                        if sq == selected:
                            selected = None
                            legal_targets = []
                        elif sq in legal_targets:
                            move = chess.Move(selected, sq)
                            piece = board.piece_at(selected)
                            if piece and piece.piece_type == chess.PAWN and chess.square_rank(sq) in (0, 7):
                                move = chess.Move(selected, sq, promotion=chess.QUEEN)
                            san = board.san(move)
                            board.push(move)
                            move_log.append(san)
                            last_move = move
                            selected = None
                            legal_targets = []
                        else:
                            piece = board.piece_at(sq)
                            if piece and piece.color == board.turn:
                                selected = sq
                                legal_targets = [m.to_square for m in board.legal_moves if m.from_square == sq]
                            else:
                                selected = None
                                legal_targets = []

        screen.fill((0, 0, 0))
        draw_board(board, selected, legal_targets, last_move, flipped)
        draw_sidebar(board, move_log, flipped)
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
