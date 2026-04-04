"""
renderer.py
-----------
Responsive rendering layer for Five in a Row.

Features:
- Fullscreen-like startup window that remains resizable.
- Two-line header with dynamic spacing and no overlap.
- Centered board layout with consistent padding.
- Improved contrast and readability.
"""

from __future__ import annotations

import math
from typing import Optional

import pygame

from core.board import Board
from core.constants import (
    COLS,
    PLAYER_ONE,
    PLAYER_TWO,
    ROWS,
)


# Modern high-contrast palette
BG_TOP = (18, 30, 48)
BG_BOTTOM = (9, 18, 32)
THINKING_BG_MINIMAX = (0x66, 0xAB, 0xCC)
THINKING_BG_MCTS = (0xE8, 0x9B, 0x7D)
WIN_BG_TOP = (64, 112, 82)
WIN_BG_BOTTOM = (35, 73, 52)
HEADER_BG = (17, 37, 64)
FOOTER_BG = (14, 30, 52)
DIVIDER = (84, 122, 174)

TEXT_PRIMARY = (242, 247, 255)
TEXT_SECONDARY = (203, 220, 242)
TEXT_MUTED = (155, 177, 204)

STATUS_COLOR = (255, 214, 120)
PLAYER_ONE_COLOR = (0x58, 0xBF, 0xEC)  # Minimax  #58bfec
PLAYER_TWO_COLOR = (0xED, 0x6B, 0x5E)  # MCTS     #ed6b5e
EMPTY_CELL = (100, 112, 127)
GRID_LINE = (0, 0, 0)
BOARD_PANEL = (23, 36, 54)
WIN_HIGHLIGHT = (255, 219, 77)
WIN_LINE = (255, 255, 255)
LAST_MOVE = (130, 245, 188)
SHADOW = (9, 16, 28)
BUTTON_BG = (45, 68, 100)
BUTTON_BG_HOVER = (60, 90, 130)
BUTTON_TEXT = (240, 246, 255)
BUTTON_DANGER_BG = (112, 52, 66)
BUTTON_DANGER_HOVER = (145, 64, 82)
BUTTON_PAUSE_BG = (73, 90, 44)
BUTTON_PAUSE_HOVER = (98, 122, 58)
SPEED_CHIP_BG = (47, 67, 96)
SPEED_CHIP_ACTIVE_BG = (93, 146, 201)
SPEED_CHIP_BORDER = (130, 170, 220)


def _trim_text(font: pygame.font.Font, text: str, max_width: int) -> str:
    """Trim text to fit max width with ellipsis."""
    if font.size(text)[0] <= max_width:
        return text
    suffix = "..."
    if font.size(suffix)[0] > max_width:
        return ""

    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        candidate = text[:mid].rstrip() + suffix
        if font.size(candidate)[0] <= max_width:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo].rstrip() + suffix


class Renderer:
    """Encapsulates all drawing logic for the game window."""

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.width, self.height = self.screen.get_size()

        self.padding = max(16, int(min(self.width, self.height) * 0.02))
        self.header_h = max(120, int(self.height * 0.18))
        self.footer_h = max(70, int(self.height * 0.11))
        self._compute_board_layout()

        pygame.font.init()
        self.title_font = pygame.font.SysFont("segoeui", max(34, int(self.header_h * 0.30)), bold=True)
        self.info_font = pygame.font.SysFont("segoeui", max(22, int(self.header_h * 0.20)), bold=True)
        self.small_font = pygame.font.SysFont("segoeui", max(18, int(self.header_h * 0.16)))
        self.small_bold = pygame.font.SysFont("segoeui", max(18, int(self.header_h * 0.16)), bold=True)

        self.reset_button_rect = pygame.Rect(0, 0, 0, 0)
        self.pause_button_rect = pygame.Rect(0, 0, 0, 0)
        self.quit_button_rect = pygame.Rect(0, 0, 0, 0)
        self.speed_option_rects: dict[float, pygame.Rect] = {}

    def _compute_board_layout(self) -> None:
        avail_w = self.width - self.padding * 2
        avail_h = self.height - self.header_h - self.footer_h - self.padding * 2

        self.cell_size = max(24, min(avail_w // COLS, avail_h // ROWS))
        self.piece_radius = max(8, int(self.cell_size * 0.38))

        self.board_w = self.cell_size * COLS
        self.board_h = self.cell_size * ROWS
        self.board_x = (self.width - self.board_w) // 2
        self.board_y = self.header_h + self.padding + max(0, (avail_h - self.board_h) // 2)

    def sync_layout(self) -> None:
        """Recompute responsive layout when the window size changes."""
        w, h = self.screen.get_size()
        if (w, h) == (self.width, self.height):
            return
        self.width, self.height = w, h
        self.padding = max(16, int(min(self.width, self.height) * 0.02))
        self.header_h = max(120, int(self.height * 0.18))
        self.footer_h = max(70, int(self.height * 0.11))
        self._compute_board_layout()

        self.title_font = pygame.font.SysFont("segoeui", max(34, int(self.header_h * 0.30)), bold=True)
        self.info_font = pygame.font.SysFont("segoeui", max(22, int(self.header_h * 0.20)), bold=True)
        self.small_font = pygame.font.SysFont("segoeui", max(18, int(self.header_h * 0.16)))
        self.small_bold = pygame.font.SysFont("segoeui", max(18, int(self.header_h * 0.16)), bold=True)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def draw_frame(
        self,
        board: Board,
        *,
        status_text: str,
        turn_name: str,
        depth: int,
        sims: int,
        speed: float,
        thinking: bool = False,
        thinking_agent: str = "",
        paused: bool = False,
        winning_cells: Optional[list[tuple[int, int]]] = None,
        animated_piece: Optional[tuple[int, int, float]] = None,
        last_move: Optional[tuple[int, int]] = None,
        hovered_col: Optional[int] = None,
    ) -> None:
        """
        Draw the full frame.

        Parameters
        ----------
        board : Board
            Current board state.
        status_text : str
            Main status text shown in top panel.
        thinking : bool
            If True, show pulsating "thinking" indicator.
        thinking_agent : str
            Name of agent currently calculating.
        winning_cells : Optional[list[tuple[int, int]]]
            Cells to highlight in gold when someone wins.
        animated_piece : Optional[tuple[int, int, float]]
            Temporary overlay piece as (player_token, col, y_pixels).
            Used while drop animation is active.
        """
        self.sync_layout()
        winner = "wins" in status_text.lower()
        self._draw_background(thinking=thinking, thinking_agent=thinking_agent, winner=winner)
        self._draw_header(status_text, turn_name, depth, sims, speed, thinking)
        self._draw_board_grid(hovered_col)
        self._draw_pieces(board, winning_cells, last_move, paused)

        if animated_piece is not None:
            player, col, y_px = animated_piece
            self._draw_piece_at_pixel(player, col, y_px)

        pygame.display.flip()

    # ------------------------------------------------------------------
    # Layer: background + header
    # ------------------------------------------------------------------

    def _draw_background(self, thinking: bool, thinking_agent: str, winner: bool) -> None:
        top_color = BG_TOP
        bottom_color = BG_BOTTOM
        if winner:
            top_color = WIN_BG_TOP
            bottom_color = WIN_BG_BOTTOM
        elif thinking:
            if "Minimax" in thinking_agent:
                top_color = THINKING_BG_MINIMAX
                bottom_color = (
                    max(0, THINKING_BG_MINIMAX[0] - 25),
                    max(0, THINKING_BG_MINIMAX[1] - 25),
                    max(0, THINKING_BG_MINIMAX[2] - 25),
                )
            elif "MCTS" in thinking_agent or "Monte" in thinking_agent:
                top_color = THINKING_BG_MCTS
                bottom_color = (
                    max(0, THINKING_BG_MCTS[0] - 25),
                    max(0, THINKING_BG_MCTS[1] - 25),
                    max(0, THINKING_BG_MCTS[2] - 25),
                )

        for y in range(self.height):
            t = y / max(1, self.height - 1)
            color = (
                int(top_color[0] + (bottom_color[0] - top_color[0]) * t),
                int(top_color[1] + (bottom_color[1] - top_color[1]) * t),
                int(top_color[2] + (bottom_color[2] - top_color[2]) * t),
            )
            pygame.draw.line(self.screen, color, (0, y), (self.width, y))

    def _draw_header(
        self,
        status_text: str,
        turn_name: str,
        depth: int,
        sims: int,
        speed: float,
        thinking: bool,
    ) -> None:
        header_rect = pygame.Rect(0, 0, self.width, self.header_h)
        pygame.draw.rect(self.screen, HEADER_BG, header_rect)

        left = self.padding
        right = self.width - self.padding
        line1_y = max(8, int(self.header_h * 0.10))
        line2_y = line1_y + self.title_font.get_height() + max(8, int(self.header_h * 0.08))

        title = self.title_font.render("FIVE IN A ROW", True, TEXT_PRIMARY)
        self.screen.blit(title, (left, line1_y))

        dot_size = max(5, int(self.small_font.get_height() * 0.28))
        max_status_w = max(140, right - (left + title.get_width() + 40) - (dot_size * 2 + 10))
        status_safe = _trim_text(self.info_font, status_text, max_status_w)

        pulse = 0.70 + 0.30 * math.sin(pygame.time.get_ticks() / 220.0)
        status_color = STATUS_COLOR if thinking else TEXT_SECONDARY
        if thinking:
            if "Minimax" in turn_name:
                status_color = PLAYER_ONE_COLOR
            elif "MCTS" in turn_name or "Monte" in turn_name:
                status_color = PLAYER_TWO_COLOR
        status_draw = (
            int(status_color[0] * pulse) if thinking else status_color[0],
            int(status_color[1] * pulse) if thinking else status_color[1],
            int(status_color[2] * pulse) if thinking else status_color[2],
        )

        status_surface = self.info_font.render(status_safe, True, status_draw)
        status_x = right - status_surface.get_width()
        status_y = line1_y + max(0, (title.get_height() - status_surface.get_height()) // 2)

        if "wins" in status_text.lower():
            pad_x = 12
            pad_y = 6
            banner_rect = pygame.Rect(
                status_x - pad_x,
                status_y - pad_y,
                status_surface.get_width() + pad_x * 2,
                status_surface.get_height() + pad_y * 2,
            )
            winner_bg = (36, 88, 56)
            if "MCTS" in status_text or "Monte" in status_text:
                winner_bg = (120, 61, 54)
            elif "Minimax" in status_text:
                winner_bg = (47, 92, 118)
            pygame.draw.rect(self.screen, SHADOW, banner_rect.move(0, 3), border_radius=10)
            pygame.draw.rect(self.screen, winner_bg, banner_rect, border_radius=10)
            pygame.draw.rect(self.screen, WIN_LINE, banner_rect, width=2, border_radius=10)

        if thinking:
            dot_x = status_x - dot_size - 10
            dot_y = status_y + status_surface.get_height() // 2
            pygame.draw.circle(self.screen, status_draw, (dot_x, dot_y), dot_size)

        self.screen.blit(status_surface, (status_x, status_y))

        # Line 2 info row with explicit speed selector chips.
        items = [
            ("Turn", turn_name, PLAYER_ONE_COLOR if "Minimax" in turn_name else PLAYER_TWO_COLOR),
            ("Depth", str(depth), TEXT_PRIMARY),
            ("Sims", str(sims), TEXT_PRIMARY),
        ]
        label_surfaces = [self.small_font.render(f"{k}:", True, TEXT_MUTED) for k, _, _ in items]
        value_surfaces = [self.small_bold.render(v, True, c) for _, v, c in items]
        widths = [ls.get_width() + 8 + vs.get_width() for ls, vs in zip(label_surfaces, value_surfaces)]

        speed_label = self.small_font.render("Speed:", True, TEXT_MUTED)
        speed_values = [0.25, 0.5, 0.75, 1.0]
        speed_texts = ["0.25x", "0.5x", "0.75x", "1x"]
        chip_h = max(24, self.small_font.get_height() + 8)
        chip_rects: list[pygame.Rect] = []
        for text in speed_texts:
            tw = self.small_bold.size(text)[0]
            chip_rects.append(pygame.Rect(0, 0, tw + 22, chip_h))
        chips_total_w = sum(rect.width for rect in chip_rects) + 8 * (len(chip_rects) - 1)
        speed_segment_w = speed_label.get_width() + 10 + chips_total_w

        total = sum(widths)
        gaps = len(items)
        available = right - left
        gap = 24 if gaps <= 0 else max(20, min(40, (available - total) // gaps))

        row_width = total + gap * max(0, gaps) + speed_segment_w
        x = left + max(0, (available - row_width) // 2)
        for idx, (ls, vs) in enumerate(zip(label_surfaces, value_surfaces)):
            self.screen.blit(ls, (x, line2_y))
            x += ls.get_width() + 8
            self.screen.blit(vs, (x, line2_y))
            x += vs.get_width()
            if idx < gaps:
                x += gap

        # Draw "Speed:" then selectable speed options.
        self.screen.blit(speed_label, (x, line2_y))
        x += speed_label.get_width() + 10

        self.speed_option_rects.clear()
        mouse_pos = pygame.mouse.get_pos()
        for idx, rect in enumerate(chip_rects):
            rect.x = x
            rect.y = line2_y - max(2, (rect.height - self.small_font.get_height()) // 2)

            value = speed_values[idx]
            text = speed_texts[idx]

            active = abs(speed - value) < 0.001
            hover = rect.collidepoint(mouse_pos)
            fill = SPEED_CHIP_ACTIVE_BG if active else SPEED_CHIP_BG
            if hover and not active:
                fill = (
                    min(255, fill[0] + 18),
                    min(255, fill[1] + 18),
                    min(255, fill[2] + 18),
                )

            pygame.draw.rect(self.screen, fill, rect, border_radius=8)
            pygame.draw.rect(self.screen, SPEED_CHIP_BORDER, rect, width=2, border_radius=8)

            text_surface = self.small_bold.render(text, True, BUTTON_TEXT)
            tx = rect.centerx - text_surface.get_width() // 2
            ty = rect.centery - text_surface.get_height() // 2
            self.screen.blit(text_surface, (tx, ty))

            self.speed_option_rects[value] = rect.copy()
            x += rect.width + 8

        pygame.draw.line(self.screen, DIVIDER, (0, self.header_h - 1), (self.width, self.header_h - 1), width=2)

    # ------------------------------------------------------------------
    # Layer: board + pieces
    # ------------------------------------------------------------------

    def _draw_board_grid(self, hovered_col: Optional[int]) -> None:
        panel_rect = pygame.Rect(
            self.board_x - self.padding // 2,
            self.board_y - self.padding // 2,
            self.board_w + self.padding,
            self.board_h + self.padding,
        )
        shadow = panel_rect.move(0, 6)
        pygame.draw.rect(self.screen, SHADOW, shadow, border_radius=16)
        pygame.draw.rect(self.screen, BOARD_PANEL, panel_rect, border_radius=18)
        pygame.draw.rect(self.screen, GRID_LINE, panel_rect, width=5, border_radius=18)

        if hovered_col is not None:
            x = self.board_x + hovered_col * self.cell_size
            overlay = pygame.Surface((self.cell_size, self.board_h), pygame.SRCALPHA)
            overlay.fill((124, 170, 240, 45))
            self.screen.blit(overlay, (x, self.board_y))

        for row in range(ROWS):
            for col in range(COLS):
                x = self.board_x + col * self.cell_size
                y = self.board_y + row * self.cell_size

                cx = x + self.cell_size // 2
                cy = y + self.cell_size // 2
                pygame.draw.circle(self.screen, EMPTY_CELL, (cx, cy), self.piece_radius)
                pygame.draw.circle(self.screen, GRID_LINE, (cx, cy), self.piece_radius, width=3)

    def _draw_pieces(
        self,
        board: Board,
        winning_cells: Optional[list[tuple[int, int]]] = None,
        last_move: Optional[tuple[int, int]] = None,
        paused: bool = False,
    ) -> None:
        winning_set = set(winning_cells or [])

        for row in range(ROWS):
            for col in range(COLS):
                token = int(board.grid[row, col])
                if token == 0:
                    continue

                cx, cy = self._cell_center(row, col)
                is_winning_piece = (row, col) in winning_set
                self._draw_token_circle(token, cx, cy, is_winning_piece)

        if winning_cells is not None and len(winning_cells) >= 2:
            self._draw_winning_line(winning_cells)

        if last_move is not None:
            lr, lc = last_move
            if 0 <= lr < ROWS and 0 <= lc < COLS:
                cx, cy = self._cell_center(lr, lc)
                pygame.draw.circle(self.screen, LAST_MOVE, (cx, cy), self.piece_radius + 3, width=3)

        if paused:
            label = self.info_font.render("PAUSED", True, TEXT_PRIMARY)
            lx = self.board_x + self.board_w // 2 - label.get_width() // 2
            ly = self.board_y - label.get_height() - 8
            self.screen.blit(label, (lx, ly))

        pygame.draw.rect(self.screen, FOOTER_BG, pygame.Rect(0, self.height - self.footer_h, self.width, self.footer_h))
        pygame.draw.line(self.screen, DIVIDER, (0, self.height - self.footer_h), (self.width, self.height - self.footer_h), width=2)
        self._draw_footer_buttons(paused)

    def _draw_piece_at_pixel(self, player: int, col: int, y_px: float) -> None:
        """Draw animated overlay piece at arbitrary pixel Y position."""
        x = self.board_x + col * self.cell_size + self.cell_size // 2
        y = int(y_px)
        self._draw_token_circle(player, x, y, highlight=False)

    def _draw_token_circle(self, player: int, cx: int, cy: int, highlight: bool) -> None:
        color = PLAYER_ONE_COLOR if player == PLAYER_ONE else PLAYER_TWO_COLOR

        # Drop shadow to give slight depth
        pygame.draw.circle(self.screen, SHADOW, (cx + 2, cy + 4), self.piece_radius)
        pygame.draw.circle(self.screen, color, (cx, cy), self.piece_radius)

        # Optional winner ring
        if highlight:
            pygame.draw.circle(self.screen, WIN_HIGHLIGHT, (cx, cy), self.piece_radius + 4, width=4)

    def _draw_winning_line(self, winning_cells: list[tuple[int, int]]) -> None:
        """Draw one clear line through the first and last winning cells."""
        start_row, start_col = winning_cells[0]
        end_row, end_col = winning_cells[-1]

        sx, sy = self._cell_center(start_row, start_col)
        ex, ey = self._cell_center(end_row, end_col)

        dx = ex - sx
        dy = ey - sy
        length = math.hypot(dx, dy)
        if length <= 0.1:
            return

        ux = dx / length
        uy = dy / length
        extend = self.piece_radius * 0.85
        p1 = (int(sx - ux * extend), int(sy - uy * extend))
        p2 = (int(ex + ux * extend), int(ey + uy * extend))

        # Plain white line as requested.
        width = max(4, self.piece_radius // 4)
        pygame.draw.line(self.screen, WIN_LINE, p1, p2, width)

    def _draw_footer_buttons(self, paused: bool) -> None:
        mouse_pos = pygame.mouse.get_pos()

        btn_h = max(38, int(self.footer_h * 0.56))
        btn_w = max(120, int(self.width * 0.12))
        gap = max(22, int(self.width * 0.02))
        y = self.height - self.footer_h + (self.footer_h - btn_h) // 2
        x_start = (self.width - (btn_w * 3 + gap * 2)) // 2

        self.reset_button_rect = pygame.Rect(x_start, y, btn_w, btn_h)
        self.pause_button_rect = pygame.Rect(x_start + btn_w + gap, y, btn_w, btn_h)
        self.quit_button_rect = pygame.Rect(x_start + (btn_w + gap) * 2, y, btn_w, btn_h)

        reset_hover = self.reset_button_rect.collidepoint(mouse_pos)
        pause_hover = self.pause_button_rect.collidepoint(mouse_pos)
        quit_hover = self.quit_button_rect.collidepoint(mouse_pos)

        self._draw_button(
            rect=self.reset_button_rect,
            label="Reset",
            bg=BUTTON_BG_HOVER if reset_hover else BUTTON_BG,
        )
        self._draw_button(
            rect=self.pause_button_rect,
            label="Resume" if paused else "Pause",
            bg=BUTTON_PAUSE_HOVER if pause_hover else BUTTON_PAUSE_BG,
        )
        self._draw_button(
            rect=self.quit_button_rect,
            label="Quit",
            bg=BUTTON_DANGER_HOVER if quit_hover else BUTTON_DANGER_BG,
        )

    def _draw_button(self, rect: pygame.Rect, label: str, bg: tuple[int, int, int]) -> None:
        pygame.draw.rect(self.screen, SHADOW, rect.move(0, 3), border_radius=10)
        pygame.draw.rect(self.screen, bg, rect, border_radius=10)
        pygame.draw.rect(self.screen, GRID_LINE, rect, width=2, border_radius=10)

        label_surface = self.small_bold.render(label, True, BUTTON_TEXT)
        lx = rect.centerx - label_surface.get_width() // 2
        ly = rect.centery - label_surface.get_height() // 2
        self.screen.blit(label_surface, (lx, ly))

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------

    @staticmethod
    def _screen_desktop_size() -> tuple[int, int]:
        info = pygame.display.Info()
        return info.current_w, info.current_h

    def _cell_center(self, row: int, col: int) -> tuple[int, int]:
        x = self.board_x + col * self.cell_size + self.cell_size // 2
        y = self.board_y + row * self.cell_size + self.cell_size // 2
        return x, y

    def get_hovered_column(self, mouse_pos: tuple[int, int]) -> Optional[int]:
        board_rect = pygame.Rect(self.board_x, self.board_y, self.board_w, self.board_h)
        if not board_rect.collidepoint(mouse_pos):
            return None
        col = (mouse_pos[0] - self.board_x) // self.cell_size
        return int(col) if 0 <= col < COLS else None

    def get_button_action(self, mouse_pos: tuple[int, int]) -> Optional[str]:
        if self.reset_button_rect.collidepoint(mouse_pos):
            return "reset"
        if self.pause_button_rect.collidepoint(mouse_pos):
            return "pause"
        if self.quit_button_rect.collidepoint(mouse_pos):
            return "quit"
        for speed_value, rect in self.speed_option_rects.items():
            if rect.collidepoint(mouse_pos):
                return f"speed:{speed_value}"
        return None

    def drop_start_y(self) -> float:
        return float(self.board_y - self.piece_radius - 10)

    def drop_target_y(self, row: int) -> float:
        return float(self.board_y + row * self.cell_size + self.cell_size // 2)


def create_screen(width: Optional[int] = None, height: Optional[int] = None) -> pygame.Surface:
    """Create a decorated resizable window with visible OS controls."""
    if width is None or height is None:
        info = pygame.display.Info()
        width = max(960, int(info.current_w * 0.86))
        height = max(720, int(info.current_h * 0.86))
    return pygame.display.set_mode((width, height), pygame.RESIZABLE)
