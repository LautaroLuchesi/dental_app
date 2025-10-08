import sys
import pygame

from modulos.config import WIN_W, WIN_H, MARGIN, BG, UI_BORDER, HELP_LINES
from modulos.ui import (
    build_layout_rects, draw_palette, palette_hit_visual,
    draw_instruction_panel, indexable_visuals
)
from .primitives import PALETTE_ITEMS, build_surface_from_item
from .sprites import Placeable
from .assets import load_mouth

# usar export_any (diálogo carpeta + formato). Si no existe, cae a export_pdf.
try:
    from .export_pdf import export_any as export_save
except Exception:
    from .export_pdf import export_pdf as export_save

def menu() -> None:
    """
    Ejecuta el loop principal de la app (UI de colocación de dientes/artefactos).

    Qué hace
    --------
    - Crea la ventana Pygame al tamaño configurado, arma los rectángulos de
      la "boca" (área de trabajo) y la paleta, carga la imagen de la boca,
      y entra en un bucle de eventos para interactuar con piezas "Placeable".

    Atajos de teclado
    -----------------
    ESC: salir de la app
    S  : Guardar como… (elige carpeta y formato PDF/PNG/JPG)
    C  : limpiar todas las piezas
    TAB: siguiente ítem en la paleta

    Q/A: escala + / − de la pieza seleccionada (mano izquierda)
    Z/X: rotar − / + la pieza seleccionada (mano izquierda)
    D  : duplicar la pieza seleccionada (se crea una copia desplazada)

    Mouse
    -----
    Click Izq dentro de la paleta  : selecciona un ítem de la paleta
    Click Izq dentro de la boca    : selecciona/mueve pieza; click vacío crea pieza
    Arrastrar                      : mueve la pieza seleccionada
    Click Der dentro de la boca    : borra la pieza bajo el cursor
    Rueda                          : escala ± la pieza seleccionada

    Efectos
    -------
    - Dibuja la boca, las piezas y la paleta; muestra un panel de ayuda.
    - Llama a `export_save(...)` para guardar (debe ser `export_any` o `export_pdf`
      según tu módulo `export_pdf.py`).
    - No retorna nada; cierra Pygame al salir.
    """
    pygame.init()
    pygame.display.set_caption("Dientes + Artefactos (modular)")

    # Fuente (no usada en este bloque; podés quitarla si no la necesitás)
    FONT = pygame.font.SysFont(None, 22)  # noqa: F841 (informativa)

    # Ventana principal
    WIN = pygame.display.set_mode((WIN_W, WIN_H))

    # Layout de rectángulos (área boca y paleta)
    MOUTH_RECT, PALETTE_RECT = build_layout_rects(WIN_W, WIN_H, MARGIN)

    # Boca (surface escalada + rect)
    mouth, mouth_rect = load_mouth(MOUTH_RECT)

    # Estado de interacción
    sprites: list[Placeable] = []
    clock = pygame.time.Clock()
    dragging = False
    drag_idx: int | None = None
    drag_offset = (0, 0)
    current_visual_sel = 0

    # Pasos de transformación
    STEP = 0.05       # escala por pulsación/rueda
    ANGLE_STEP = 3    # grados por pulsación

    running = True
    while running:
        mouse = pygame.mouse.get_pos()
        hover_vis: int | None = None

        # ------------------ EVENTOS ------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # Teclado
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                # Guardar como… (elige carpeta + formato)
                elif event.key == pygame.K_s:
                    export_save(mouth, mouth_rect, MOUTH_RECT, sprites)

                # Limpiar todas las piezas
                elif event.key == pygame.K_c:
                    sprites.clear()

                # Siguiente ítem en paleta
                elif event.key == pygame.K_TAB:
                    current_visual_sel = (current_visual_sel + 1) % len(indexable_visuals)

                # Escala (mano izquierda)
                elif event.key == pygame.K_q:
                    if drag_idx is not None:
                        sprites[drag_idx].set_scale(sprites[drag_idx].scale + STEP)
                elif event.key == pygame.K_a:
                    if drag_idx is not None:
                        sprites[drag_idx].set_scale(sprites[drag_idx].scale - STEP)

                # Rotar (mano izquierda)
                elif event.key == pygame.K_z:
                    if drag_idx is not None:
                        sprites[drag_idx].set_angle(sprites[drag_idx].angle - ANGLE_STEP)
                elif event.key == pygame.K_x:
                    if drag_idx is not None:
                        sprites[drag_idx].set_angle(sprites[drag_idx].angle + ANGLE_STEP)

                # Duplicar pieza seleccionada
                elif event.key == pygame.K_d:
                    if drag_idx is not None:
                        src = sprites[drag_idx]
                        new_center = (src.rect.centerx + 16, src.rect.centery + 16)
                        dup = Placeable(src.base, new_center, scale=src.scale, angle=src.angle)
                        sprites.append(dup)
                        drag_idx = len(sprites) - 1  # seleccionar la copia

            # Rueda del mouse para escala
            elif event.type == pygame.MOUSEWHEEL:
                if drag_idx is not None:
                    if event.y > 0:
                        sprites[drag_idx].set_scale(sprites[drag_idx].scale + STEP)
                    elif event.y < 0:
                        sprites[drag_idx].set_scale(sprites[drag_idx].scale - STEP)

            # Mouse
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    # Click en paleta → cambiar selección
                    hit_vis = palette_hit_visual(PALETTE_RECT, event.pos)
                    if hit_vis is not None:
                        current_visual_sel = hit_vis
                    # Click en boca → seleccionar/mover o crear pieza
                    elif MOUTH_RECT.collidepoint(event.pos):
                        found = False
                        for i in range(len(sprites) - 1, -1, -1):
                            if sprites[i].rect.collidepoint(event.pos):
                                drag_idx = i
                                dragging = True
                                drag_offset = (
                                    event.pos[0] - sprites[i].rect.x,
                                    event.pos[1] - sprites[i].rect.y
                                )
                                found = True
                                break
                        if not found:
                            real_items = [it for it in PALETTE_ITEMS if "section" not in it]
                            it = real_items[current_visual_sel]
                            base_surf = build_surface_from_item(it)
                            cx = min(max(event.pos[0], MOUTH_RECT.left), MOUTH_RECT.right)
                            cy = min(max(event.pos[1], MOUTH_RECT.top),  MOUTH_RECT.bottom)
                            sp = Placeable(base_surf, (cx, cy), scale=1.0, angle=0.0)
                            sprites.append(sp)
                            drag_idx = len(sprites) - 1
                            dragging = True
                            drag_offset = (event.pos[0] - sp.rect.x, event.pos[1] - sp.rect.y)

                # Click derecho → borrar pieza bajo cursor
                elif event.button == 3 and MOUTH_RECT.collidepoint(event.pos):
                    for i in range(len(sprites) - 1, -1, -1):
                        if sprites[i].rect.collidepoint(event.pos):
                            sprites.pop(i)
                            if drag_idx == i:
                                drag_idx = None
                            break

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    dragging = False

            elif event.type == pygame.MOUSEMOTION:
                if dragging and drag_idx is not None:
                    sp = sprites[drag_idx]
                    nx = event.pos[0] - drag_offset[0]
                    ny = event.pos[1] - drag_offset[1]
                    sp.rect.x = max(MOUTH_RECT.left, min(nx, MOUTH_RECT.right - sp.rect.width))
                    sp.rect.y = max(MOUTH_RECT.top,  min(ny, MOUTH_RECT.bottom - sp.rect.height))

        # Hover visual en paleta
        if PALETTE_RECT.collidepoint(mouse):
            hit_vis = palette_hit_visual(PALETTE_RECT, mouse)
            if hit_vis is not None:
                hover_vis = hit_vis

        # ------------------ RENDER ------------------
        WIN.fill(BG)
        pygame.draw.rect(WIN, (50, 55, 65), MOUTH_RECT, border_radius=10)

        if mouth is not None:
            WIN.blit(mouth, mouth_rect.topleft)

        for sp in sprites:
            WIN.blit(sp.image, sp.rect)

        draw_palette(WIN, PALETTE_RECT, hover_idx_visual=hover_vis, current_visual_sel=current_visual_sel)
        pygame.draw.rect(WIN, UI_BORDER, MOUTH_RECT, 2, border_radius=10)

        draw_instruction_panel(WIN, WIN_W, PALETTE_RECT, HELP_LINES)

        pygame.display.flip()
        clock.tick(120)

    pygame.quit()
    sys.exit()




