import math
import pygame


__all__ = [
    "draw_capsule",
    "draw_arc",
    "make_thumb_from_surface",
    "draw_wrapped_lines",
    ]


import math
import pygame
from typing import Iterable, List, Sequence, Tuple


def draw_capsule(
    surface: pygame.Surface,
    color_fill: Tuple[int, int, int] | Tuple[int, int, int, int],
    rect: pygame.Rect | Tuple[int, int, int, int],
    radius: int,
    width: int = 0,
    color_edge: Tuple[int, int, int] | Tuple[int, int, int, int] | None = None,
    edge_w: int = 2,
) -> None:
    """
    Dibuja una "cápsula" (rectángulo con esquinas redondeadas).

    Parámetros
    ----------
    surface : pygame.Surface
        Superficie destino donde se dibuja.
    color_fill : (R, G, B) o (R, G, B, A)
        Color de relleno del rectángulo. Si `width > 0`, actúa como color del trazo.
    rect : pygame.Rect o (x, y, w, h)
        Área a dibujar.
    radius : int
        Radio de las esquinas redondeadas (en píxeles).
    width : int, por defecto 0
        Grosor del trazo. Si es 0, se rellena el rectángulo; si es > 0, solo se dibuja el borde.
    color_edge : (R, G, B[, A]) o None, por defecto None
        Color del contorno adicional cuando `width == 0`. Si es None, no se dibuja contorno extra.
    edge_w : int, por defecto 2
        Grosor del contorno adicional cuando `width == 0` y `color_edge` no es None.

    Notas
    -----
    • Para tener *relleno + contorno*, dejá `width=0` y pasá `color_edge`.
    • Para tener *solo contorno*, pasá `width > 0` (en ese caso `color_edge` se ignora).
    """
    pygame.draw.rect(surface, color_fill, rect, border_radius=radius, width=width)
    if color_edge and width == 0:
        pygame.draw.rect(surface, color_edge, rect, width=edge_w, border_radius=radius)


def draw_arc(
    surface: pygame.Surface,
    color: Tuple[int, int, int] | Tuple[int, int, int, int],
    rect: pygame.Rect | Tuple[int, int, int, int],
    start_deg: float,
    end_deg: float,
    width: int = 3,
) -> None:
    """
    Dibuja un arco de circunferencia (en grados).

    Parámetros
    ----------
    surface : pygame.Surface
        Superficie destino.
    color : (R, G, B) o (R, G, B, A)
        Color del arco.
    rect : pygame.Rect o (x, y, w, h)
        Rectángulo delimitador de la elipse base del arco.
    start_deg : float
        Ángulo inicial en grados (0° apunta a +X; antihorario).
    end_deg : float
        Ángulo final en grados.
    width : int, por defecto 3
        Grosor del trazo en píxeles.

    Nota
    ----
    Convierte internamente `start_deg` y `end_deg` a radianes (usa `math.radians`).
    """
    pygame.draw.arc(surface, color, rect, math.radians(start_deg), math.radians(end_deg), width)


def make_thumb_from_surface(
    surf: pygame.Surface,
    box: Tuple[int, int] = (30, 30),
) -> pygame.Surface:
    """
    Genera un thumbnail de `surf` que encaje dentro de `box`, manteniendo proporción.

    Parámetros
    ----------
    surf : pygame.Surface
        La superficie original.
    box : (max_w, max_h), por defecto (30, 30)
        Tamaño máximo permitido para el thumbnail.

    Returns
    -------
    pygame.Surface
        La *misma* superficie si no necesita reducción, o una **nueva** superficie
        reescalada si `surf` excede `box`.

    Notas
    -----
    • Escala uniforme: se usa el menor factor entre `max_w / w` y `max_h / h`.
    • Nunca agranda imágenes (tope 1.0). Solo reduce si es necesario.
    """
    w, h = surf.get_size()
    scale = min(box[0] / w, box[1] / h, 1.0)
    if scale < 1.0:
        surf = pygame.transform.smoothscale(surf, (int(w * scale), int(h * scale)))
    return surf


def draw_wrapped_lines(
    surface: pygame.Surface,
    font: pygame.font.Font,
    color: Tuple[int, int, int] | Tuple[int, int, int, int],
    x: int,
    y: int,
    max_w: int,
    lines: Sequence[str],
    line_gap: int = 6,
) -> int:
    """
    Dibuja texto con ajuste por palabras (word-wrap) dentro de `max_w`.

    Parámetros
    ----------
    surface : pygame.Surface
        Superficie destino.
    font : pygame.font.Font
        Fuente para renderizar el texto (ya inicializada).
    color : (R, G, B) o (R, G, B, A)
        Color del texto.
    x : int
        Coordenada X inicial (columna izquierda).
    y : int
        Coordenada Y inicial (primera línea).
    max_w : int
        Ancho máximo (en píxeles) para cada línea antes de hacer el salto.
    lines : secuencia de str
        Lista de párrafos/filas a pintar. Cada string se envuelve por palabras.
        Si una cadena está vacía (`""`), se inserta una línea en blanco.
    line_gap : int, por defecto 6
        Espacio extra (en píxeles) entre líneas renderizadas.

    Returns
    -------
    int
        La coordenada Y donde terminó de dibujar (útil para seguir pintando debajo).

    Detalles
    --------
    • Recorre palabra por palabra y arma una línea temporal (`cur`).  
      Si agregar la siguiente palabra excede `max_w`, renderiza `cur` y pasa a la línea siguiente.
    • Altura de línea = `font.get_height()` + `line_gap`.
    """
    for raw in lines:
        words = raw.split()
        if not words:
            y += font.get_height() + line_gap
            continue

        cur = ""
        for w in words:
            test = (cur + " " + w).strip()
            if font.size(test)[0] <= max_w:
                cur = test
            else:
                surface.blit(font.render(cur, True, color), (x, y))
                y += font.get_height() + line_gap
                cur = w

        if cur:
            surface.blit(font.render(cur, True, color), (x, y))
            y += font.get_height() + line_gap

    return y

