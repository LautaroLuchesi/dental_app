import pygame
from .config import PALETTE_W, UI_BG, UI_BORDER
from .draw_utils import make_thumb_from_surface, draw_wrapped_lines
from .primitives import PALETTE_ITEMS, build_surface_from_item

__all__ = [
    "build_layout_rects",
    "draw_palette",
    "palette_hit_visual",
    "draw_instruction_panel",
    "indexable_visuals",
]

def build_layout_rects(win_w, win_h, margin):
    """
    Calcula y devuelve los rectángulos principales del layout:
    - El área de la boca (zona de trabajo).
    - El área de la paleta lateral (panel derecho con ítems).

    Parámetros
    ----------
    win_w : int
        Ancho total de la ventana principal.
    win_h : int
        Alto total de la ventana principal.
    margin : int
        Margen en píxeles entre los bordes y las secciones.

    Retorna
    -------
    (pygame.Rect, pygame.Rect)
        - `mouth_rect`: rectángulo del área de dibujo de la boca.
        - `palette_rect`: rectángulo del panel de la paleta.
    """
    mouth_rect = pygame.Rect(margin, margin, win_w - (PALETTE_W + margin*3), win_h - margin*2)
    palette_rect = pygame.Rect(win_w - margin - PALETTE_W, margin, PALETTE_W, win_h - 2*margin)
    return mouth_rect, palette_rect


# índices clickeables (excluye secciones)
indexable_visuals = [i for i, it in enumerate(PALETTE_ITEMS) if "section" not in it]


def draw_palette(surface, palette_rect, hover_idx_visual=None, current_visual_sel=None):
    """
    Dibuja el panel de la paleta (a la derecha de la pantalla).

    Parámetros
    ----------
    surface : pygame.Surface
        Superficie destino donde se dibuja (la ventana principal).
    palette_rect : pygame.Rect
        Área rectangular reservada para la paleta.
    hover_idx_visual : int | None, opcional
        Índice visual del ítem actualmente bajo el mouse (para resaltar).
    current_visual_sel : int | None, opcional
        Índice del ítem actualmente seleccionado (para marcarlo con color activo).

    Comportamiento
    --------------
    - Dibuja el fondo del panel, el título “Paleta”, y todos los ítems disponibles.
    - Secciones con clave "section" se dibujan como etiquetas de texto (no clickeables).
    - Los ítems clickeables muestran su miniatura (`thumb`) y su nombre.
    - El ítem seleccionado se pinta con un color azul más fuerte.
    - Si el mouse pasa por encima, se aclara ligeramente el color.
    """
    pygame.draw.rect(surface, UI_BG, palette_rect, border_radius=10)
    font = pygame.font.SysFont(None, 22)
    small = pygame.font.SysFont(None, 18)

    title = font.render("Paleta", True, (240, 240, 240))
    surface.blit(title, (palette_rect.x + 12, palette_rect.y + 10))

    y = palette_rect.y + 42
    h_item = 54
    visual_idx = -1

    for it in PALETTE_ITEMS:
        if "section" in it:
            lbl = small.render(it["section"], True, (200, 205, 215))
            surface.blit(lbl, (palette_rect.x + 12, y+6))
            y += 24
            continue

        visual_idx += 1
        is_sel = (visual_idx == current_visual_sel)
        r = pygame.Rect(palette_rect.x + 12, y, PALETTE_W - 24, h_item)
        bg = (60, 66, 78) if not is_sel else (75, 130, 255)
        if hover_idx_visual == visual_idx:
            bg = tuple(min(255, v+15) for v in bg)
        pygame.draw.rect(surface, bg, r, border_radius=8)

        # thumbnail del item actual
        thumb = make_thumb_from_surface(build_surface_from_item(it), (40, 40))
        surface.blit(thumb, (r.x + 8, r.y + (h_item - thumb.get_height())//2))

        lbl = font.render(it["name"], True, (240, 240, 240))
        surface.blit(lbl, (r.x + 56, r.y + 14))
        y += h_item + 8


def palette_hit_visual(palette_rect, pos):
    """
    Determina qué ítem de la paleta fue clickeado según la posición del mouse.

    Parámetros
    ----------
    palette_rect : pygame.Rect
        Rectángulo del panel de la paleta.
    pos : (int, int)
        Coordenadas (x, y) del clic o posición del cursor.

    Retorna
    -------
    int | None
        - Índice visual del ítem clickeado (para usar en `indexable_visuals`),
          o `None` si el clic no fue sobre ningún ítem.
    """
    if not palette_rect.collidepoint(pos):
        return None
    y = palette_rect.y + 42
    h_item = 54
    visual_idx = -1
    for it in PALETTE_ITEMS:
        if "section" in it:
            y += 24
            continue
        visual_idx += 1
        r = pygame.Rect(palette_rect.x + 12, y, PALETTE_W - 24, h_item)
        if r.collidepoint(pos):
            return visual_idx
        y += h_item + 8
    return None


def draw_instruction_panel(surface, win_w, palette_rect, lines):
    """
    Dibuja el panel superior con las instrucciones de uso (atajos, controles, etc.).

    Parámetros
    ----------
    surface : pygame.Surface
        Superficie destino (la ventana principal).
    win_w : int
        Ancho total de la ventana.
    palette_rect : pygame.Rect
        Rectángulo del panel de la paleta (sirve para no superponer el texto).
    lines : list[str]
        Lista de líneas de texto que se dibujan (ej. controles y atajos).

    Comportamiento
    --------------
    - Crea una placa semitransparente en la parte superior izquierda.
    - Dibuja la primera línea en color más claro (título) y el resto en color gris.
    - Ajusta el ancho del panel para no invadir la paleta.
    - El alto del panel es fijo (~155px).
    """
    INSTR = pygame.font.SysFont(None, 23)
    panel_x = 8
    panel_y = 6
    max_w_before_palette = palette_rect.left - 16 - panel_x
    panel_w = min(300, max_w_before_palette)
    if panel_w < 200:
        panel_w = max(320, min(560, win_w - panel_x - 24))

    panel_h = 155
    plate = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
    pygame.draw.rect(plate, (20, 24, 30, 180), plate.get_rect(), border_radius=10)
    surface.blit(plate, (panel_x, panel_y))

    tx = panel_x + 12
    ty = panel_y + 8
    y0 = draw_wrapped_lines(surface, INSTR, (235, 238, 245), tx, ty, panel_w - 24, [lines[0]], line_gap=6)
    draw_wrapped_lines(surface, INSTR, (215, 220, 228), tx, y0, panel_w - 24, lines[1:], line_gap=4)

    pygame.draw.rect(surface, UI_BORDER, palette_rect, 2, border_radius=10)

