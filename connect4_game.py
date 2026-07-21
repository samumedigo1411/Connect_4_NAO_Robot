import sys
import threading
import pygame
from connect4_ia import get_ai_move, check_winner, drop_piece

# ─────────────────────────────────────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────────────────────────────────────

ROWS, COLS  = 6, 7
CELL        = 100
RADIUS      = CELL // 2 - 8
HEADER      = 110

W = COLS * CELL
H = ROWS * CELL + HEADER

FPS = 60

C_BG         = (10,  14,  30)
C_BOARD      = (20,  40, 100)
C_BOARD_DARK = (15,  30,  80)
C_EMPTY      = (8,   12,  26)
C_RED        = (230,  50,  50)
C_YELLOW     = (240, 200,  30)
C_RED_GLOW   = (255, 100,  80)
C_YEL_GLOW   = (255, 225,  80)
C_WHITE      = (230, 235, 255)
C_GREY       = (100, 110, 140)
C_SHADOW     = (0,   10,  40)

HUMAN_PIECE = 'R'
AI_PIECE    = 'A'

DIFFICULTIES = {
    'EASY':   1,
    'MEDIUM': 2,
    'HARD':   5,
}

DIFF_COLORS = {
    'EASY':   (50,  180,  80),
    'MEDIUM': (220, 160,  30),
    'HARD':   (200,  40,  40),
}
DIFF_HOVER = {
    'EASY':   (80,  220, 110),
    'MEDIUM': (255, 195,  60),
    'HARD':   (255,  70,  70),
}


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def empty_board():
    return [[' '] * COLS for _ in range(ROWS)]

def col_from_mouse(x):
    return min(max(x // CELL, 0), COLS - 1)

def row_for_col(board, col):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == ' ':
            return r
    return None

def piece_color(p, glow=False):
    if p == 'R': return C_RED_GLOW if glow else C_RED
    if p == 'A': return C_YEL_GLOW if glow else C_YELLOW
    return C_EMPTY

def find_winning_cells(board):
    lines = []
    for r in range(ROWS):
        for c in range(COLS - 3):      lines.append([(r, c+i) for i in range(4)])
    for r in range(ROWS - 3):
        for c in range(COLS):          lines.append([(r+i, c) for i in range(4)])
    for r in range(ROWS - 3):
        for c in range(COLS - 3):      lines.append([(r+i, c+i) for i in range(4)])
    for r in range(ROWS - 3):
        for c in range(3, COLS):       lines.append([(r+i, c-i) for i in range(4)])
    for line in lines:
        vals = [board[r][c] for r, c in line]
        if vals[0] != ' ' and all(v == vals[0] for v in vals):
            return line
    return []


# ─────────────────────────────────────────────────────────────────────────────
# Menu screen
# ─────────────────────────────────────────────────────────────────────────────

class Button:
    def __init__(self, rect, label, color, hover_color, font):
        self.rect        = pygame.Rect(rect)
        self.label       = label
        self.color       = color
        self.hover_color = hover_color
        self.font        = font

    def draw(self, surface, mouse_pos):
        hovered = self.rect.collidepoint(mouse_pos)
        color   = self.hover_color if hovered else self.color
        pygame.draw.rect(surface, color,   self.rect, border_radius=12)
        pygame.draw.rect(surface, C_WHITE, self.rect, 2, border_radius=12)
        txt = self.font.render(self.label, True, C_WHITE)
        surface.blit(txt, txt.get_rect(center=self.rect.center))

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


def run_menu(screen, clock, fonts):
    """Difficulty selection screen. Returns (depth, label)."""
    btn_w, btn_h = 260, 64
    cx = W // 2
    y_positions = [H // 2 - 20, H // 2 + 60, H // 2 + 140]

    buttons = {}
    for (name, _), y in zip(DIFFICULTIES.items(), y_positions):
        rect = (cx - btn_w // 2, y - btn_h // 2, btn_w, btn_h)
        buttons[name] = Button(rect, name, DIFF_COLORS[name],
                               DIFF_HOVER[name], fonts['btn'])

    while True:
        mouse = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for name, btn in buttons.items():
                    if btn.is_clicked(mouse):
                        return DIFFICULTIES[name], name

        screen.fill(C_BG)

        # faint board in background
        for r in range(ROWS):
            for c in range(COLS):
                shade = C_BOARD if (r + c) % 2 == 0 else C_BOARD_DARK
                pygame.draw.rect(screen, shade,
                                 (c * CELL, HEADER + r * CELL, CELL, CELL))
                pygame.draw.circle(screen, C_EMPTY,
                                   (c * CELL + CELL//2, HEADER + r * CELL + CELL//2),
                                   RADIUS)

        # dark overlay
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((10, 14, 30, 210))
        screen.blit(overlay, (0, 0))

        title    = fonts['title'].render("CONNECT 4", True, C_WHITE)
        subtitle = fonts['main'].render("Choose difficulty", True, C_GREY)
        screen.blit(title,    title.get_rect(center=(W // 2, H // 2 - 140)))
        screen.blit(subtitle, subtitle.get_rect(center=(W // 2, H // 2 - 80)))

        for btn in buttons.values():
            btn.draw(screen, mouse)

        pygame.display.flip()
        clock.tick(FPS)


# ─────────────────────────────────────────────────────────────────────────────
# Board drawing
# ─────────────────────────────────────────────────────────────────────────────

def draw_board(surface, board, hover_col, win_cells, flash_on, fonts):
    surface.fill(C_BG)

    for r in range(ROWS):
        for c in range(COLS):
            shade = C_BOARD if (r + c) % 2 == 0 else C_BOARD_DARK
            pygame.draw.rect(surface, shade,
                             pygame.Rect(c * CELL, HEADER + r * CELL, CELL, CELL))

    for r in range(ROWS):
        for c in range(COLS):
            cx = c * CELL + CELL // 2
            cy = HEADER + r * CELL + CELL // 2
            pygame.draw.circle(surface, C_SHADOW, (cx + 3, cy + 3), RADIUS)
            p   = board[r][c]
            win = win_cells and (r, c) in win_cells
            if p == ' ':
                pygame.draw.circle(surface, C_EMPTY, (cx, cy), RADIUS)
            else:
                color = piece_color(p, glow=(win and flash_on))
                pygame.draw.circle(surface, color, (cx, cy), RADIUS)
                pygame.draw.circle(surface, (255, 255, 255, 60),
                                   (cx - RADIUS//4, cy - RADIUS//4), RADIUS//4)

    if hover_col is not None and 0 <= hover_col < COLS:
        hover_surf = pygame.Surface((CELL, ROWS * CELL), pygame.SRCALPHA)
        hover_surf.fill((255, 255, 255, 18))
        surface.blit(hover_surf, (hover_col * CELL, HEADER))

    for c in range(COLS + 1):
        pygame.draw.line(surface, C_BOARD,
                         (c * CELL, HEADER), (c * CELL, HEADER + ROWS * CELL), 1)
    for r in range(ROWS + 1):
        pygame.draw.line(surface, C_BOARD,
                         (0, HEADER + r * CELL), (W, HEADER + r * CELL), 1)


def draw_header(surface, state, hover_col, board, fonts,
                flash_on, win_cells, difficulty_label):
    # hovering piece preview
    if state == 'human_turn' and hover_col is not None:
        land_row = row_for_col(board, hover_col)
        if land_row is not None:
            cx = hover_col * CELL + CELL // 2
            cy = HEADER // 2 - 10
            pygame.draw.circle(surface, C_RED_GLOW, (cx, cy), RADIUS)
            pygame.draw.circle(surface, (255, 255, 255, 80),
                               (cx - RADIUS//4, cy - RADIUS//4), RADIUS//4)

    # difficulty badge top-right
    badge_color = DIFF_COLORS.get(difficulty_label, C_GREY)
    badge = fonts['small'].render(difficulty_label, True, badge_color)
    surface.blit(badge, (W - badge.get_width() - 10, 8))

    # status message
    msg, color = '', C_WHITE
    if state == 'human_turn':
        msg, color = "YOUR TURN  —  click a column", C_WHITE
    elif state == 'ai_thinking':
        msg, color = "AI is thinking...", C_YELLOW
    elif state == 'human_win':
        msg, color = ("YOU WIN! 🎉" if flash_on else "YOU WIN!"), C_RED_GLOW
    elif state == 'ai_win':
        msg, color = ("AI WINS!" if flash_on else "AI wins."), C_YEL_GLOW
    elif state == 'draw':
        msg, color = "IT'S A DRAW", C_GREY

    txt = fonts['main'].render(msg, True, color)
    surface.blit(txt, txt.get_rect(center=(W // 2, HEADER // 2)))

    # end-of-game hints
    if state in ('human_win', 'ai_win', 'draw'):
        h1 = fonts['small'].render("R  →  restart same difficulty", True, C_GREY)
        h2 = fonts['small'].render("M  →  back to menu", True, C_GREY)
        surface.blit(h1, h1.get_rect(center=(W // 2, HEADER - 28)))
        surface.blit(h2, h2.get_rect(center=(W // 2, HEADER - 10)))


# ─────────────────────────────────────────────────────────────────────────────
# Drop animation
# ─────────────────────────────────────────────────────────────────────────────

class DropAnimation:
    def __init__(self, col, target_row, piece):
        self.col      = col
        self.piece    = piece
        self.y        = 0.0
        self.target_y = float(target_row * CELL)
        self.speed    = 0.0
        self.gravity  = 1800.0
        self.done     = False

    def update(self, dt):
        self.speed += self.gravity * dt
        self.y     += self.speed * dt
        if self.y >= self.target_y:
            self.y    = self.target_y
            self.done = True

    def draw(self, surface):
        cx = self.col * CELL + CELL // 2
        cy = int(HEADER + self.y + CELL // 2)
        pygame.draw.circle(surface, C_SHADOW, (cx + 3, cy + 3), RADIUS)
        pygame.draw.circle(surface, piece_color(self.piece, glow=True), (cx, cy), RADIUS)
        pygame.draw.circle(surface, (255, 255, 255),
                           (cx - RADIUS//4, cy - RADIUS//4), RADIUS//4)


# ─────────────────────────────────────────────────────────────────────────────
# Game state machine
# ─────────────────────────────────────────────────────────────────────────────

class Game:
    def __init__(self, ai_depth, difficulty_label):
        self.board            = empty_board()
        self.state            = 'human_turn'
        self.hover_col        = None
        self.animation        = None
        self.win_cells        = []
        self.flash_t          = 0.0
        self.flash_on         = True
        self._ai_result       = None
        self.ai_depth         = ai_depth
        self.difficulty_label = difficulty_label

    def reset(self):
        self.__init__(self.ai_depth, self.difficulty_label)

    # ── human ────────────────────────────────────────────────────────────────

    def human_click(self, col):
        if self.state != 'human_turn':
            return
        new_board = drop_piece(self.board, col, HUMAN_PIECE)
        if new_board is None:
            return
        land_row       = row_for_col(self.board, col)
        self.board     = new_board
        self.animation = DropAnimation(col, land_row, HUMAN_PIECE)
        self.state     = 'animating_human'

    def _on_human_animation_done(self):
        result = check_winner(self.board)
        if result == HUMAN_PIECE:
            self.state     = 'human_win'
            self.win_cells = find_winning_cells(self.board)
        elif result == 'draw':
            self.state = 'draw'
        else:
            self.state = 'ai_thinking'
            self._launch_ai_thread()

    # ── AI ───────────────────────────────────────────────────────────────────

    def _launch_ai_thread(self):
        self._ai_result = None
        threading.Thread(target=self._ai_worker, daemon=True).start()

    def _ai_worker(self):
        self._ai_result = get_ai_move(self.board, AI_PIECE, depth=self.ai_depth)

    def _on_ai_done(self, col):
        new_board = drop_piece(self.board, col, AI_PIECE)
        if new_board is None:
            self.state = 'draw'
            return
        land_row       = row_for_col(self.board, col)
        self.board     = new_board
        self.animation = DropAnimation(col, land_row, AI_PIECE)
        self.state     = 'animating_ai'

    def _on_ai_animation_done(self):
        result = check_winner(self.board)
        if result == AI_PIECE:
            self.state     = 'ai_win'
            self.win_cells = find_winning_cells(self.board)
        elif result == 'draw':
            self.state = 'draw'
        else:
            self.state = 'human_turn'

    # ── update ───────────────────────────────────────────────────────────────

    def update(self, dt):
        if self.state in ('human_win', 'ai_win'):
            self.flash_t += dt
            self.flash_on = int(self.flash_t * 3) % 2 == 0

        if self.state == 'ai_thinking' and self._ai_result is not None:
            col = self._ai_result
            self._ai_result = None
            self._on_ai_done(col)

        if self.animation:
            self.animation.update(dt)
            if self.animation.done:
                anim_state     = self.state
                self.animation = None
                if anim_state == 'animating_human':
                    self._on_human_animation_done()
                elif anim_state == 'animating_ai':
                    self._on_ai_animation_done()

    # ── draw ─────────────────────────────────────────────────────────────────

    def draw(self, surface, fonts):
        draw_state = 'human_turn' if self.state == 'animating_human' else self.state
        draw_hover = self.hover_col if self.state == 'human_turn' else None

        draw_board(surface, self.board, draw_hover,
                   self.win_cells, self.flash_on, fonts)

        if self.animation:
            self.animation.draw(surface)

        draw_header(surface, draw_state, self.hover_col,
                    self.board, fonts, self.flash_on,
                    self.win_cells, self.difficulty_label)


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Connect 4  —  Human vs AI")
    clock  = pygame.time.Clock()

    fonts = {
        'title': pygame.font.SysFont('segoeui', 52, bold=True),
        'main':  pygame.font.SysFont('segoeui', 28, bold=True),
        'btn':   pygame.font.SysFont('segoeui', 26, bold=True),
        'small': pygame.font.SysFont('segoeui', 18),
    }

    while True:
        # show menu, get difficulty
        ai_depth, diff_label = run_menu(screen, clock, fonts)
        game = Game(ai_depth, diff_label)

        # game loop
        running = True
        while running:
            dt = clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        game.reset()
                    if event.key == pygame.K_m:
                        running = False          # back to menu
                if event.type == pygame.MOUSEMOTION:
                    game.hover_col = col_from_mouse(event.pos[0])
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if game.state == 'human_turn':
                        game.human_click(col_from_mouse(event.pos[0]))

            game.update(dt)
            game.draw(screen, fonts)
            pygame.display.flip()


if __name__ == '__main__':
    main()