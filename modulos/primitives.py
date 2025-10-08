import pygame
from modulos.config import IVORYS, GOLD, BROWN, MAJOR_BLUE, DARK_STEEL, RET_MINT
from modulos.draw_utils import draw_capsule, draw_arc

# Dientes
TEETH = [
    {"family":"tooth","name":"Incisivo","shape":"ellipse","base":(42,54),"fill":IVORYS[0],"edge":(190,190,190)},
    {"family":"tooth","name":"Canino","shape":"tri","base":(46,64),"fill":IVORYS[1],"edge":(185,185,185)},
    {"family":"tooth","name":"Premolar","shape":"round","base":(56,56),"fill":IVORYS[2],"edge":(180,180,180)},
    {"family":"tooth","name":"Molar","shape":"rect2","base":(66,58),"fill":IVORYS[3],"edge":(175,175,175)},
]

# Artefactos
ARTIFACTS = [
    {"family":"artifact","name":"Rejilla (X)","kind":"grid_x","size":(56,56),"fill":GOLD},
    {"family":"artifact","name":"Apoyo","kind":"support","size":(26,26),"fill":BROWN},
    {"family":"artifact","name":"Conector mayor","kind":"major_arc","size":(220,120),"fill":MAJOR_BLUE},
    {"family":"artifact","name":"Conector menor","kind":"minor_bar","size":(90,18),"fill":DARK_STEEL},
    {"family":"artifact","name":"Retenedor \"]\"","kind":"ret_bracket","size":(90,120),"fill":RET_MINT},
]

# Paleta completa
PALETTE_ITEMS = [{"section":"Dientes"}] + TEETH + [{"section":"Artefactos"}] + ARTIFACTS

import pygame
from typing import Dict, Tuple, Any


def render_tooth(tdef: Dict[str, Any]) -> pygame.Surface:
    """
    Renderiza un diente en una Surface nueva según su definición.

    Parámetros
    ----------
    tdef : dict
        Diccionario con la definición del diente. Claves esperadas:
        - "base" : tuple[int, int]  → (ancho, alto) de la surface base.
        - "fill" : tuple[int,int,int] | tuple[int,int,int,int] → color de relleno (RGB/RGBA).
        - "edge" : tuple[int,int,int] | tuple[int,int,int,int] → color del borde (RGB/RGBA).
        - "shape": str → forma del diente; uno de:
            * "ellipse" → óvalo con borde.
            * "round"   → círculo con borde (radio = min(w,h)//2 - 1).
            * "rect2"   → rectángulo con esquinas redondeadas (border_radius=6) + borde.
            * "tri"     → triángulo isósceles (punta arriba) + borde.
            * (cualquier otro valor) → rectángulo normal + borde.

    Retorna
    -------
    pygame.Surface
        Surface del tamaño `tdef["base"]` con el diente ya dibujado (fondo transparente).

    Notas
    -----
    - No escala la forma; el tamaño exacto es `tdef["base"]`.
    - Usá RGBA si necesitás transparencia diferente del fondo.
    """
    w, h = tdef["base"]
    fill = tdef["fill"]
    edge = tdef["edge"]

    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    rect = pygame.Rect(0, 0, w, h)

    shp = tdef["shape"]
    if shp == "ellipse":
        pygame.draw.ellipse(surf, fill, rect)
        pygame.draw.ellipse(surf, edge, rect, 2)

    elif shp == "round":
        r = min(w, h) // 2 - 1
        pygame.draw.circle(surf, fill, (w // 2, h // 2), r)
        pygame.draw.circle(surf, edge, (w // 2, h // 2), r, 2)

    elif shp == "rect2":
        pygame.draw.rect(surf, fill, rect, border_radius=6)
        pygame.draw.rect(surf, edge, rect, 2, border_radius=6)

    elif shp == "tri":
        p1 = (w // 2, 2)
        p2 = (3, h - 3)
        p3 = (w - 3, h - 3)
        pygame.draw.polygon(surf, fill, (p1, p2, p3))
        pygame.draw.polygon(surf, edge, (p1, p2, p3), 2)

    else:
        pygame.draw.rect(surf, fill, rect)
        pygame.draw.rect(surf, edge, rect, 2)

    return surf


def render_artifact(adef: Dict[str, Any]) -> pygame.Surface:
    """
    Renderiza un artefacto (rejilla, apoyo, conectores, retenedor) según su definición.

    Parámetros
    ----------
    adef : dict
        Diccionario con la definición del artefacto. Claves esperadas:
        - "kind": str → tipo del artefacto; uno de:
            * "grid_x"      → cuadro lleno con X y borde.
            * "support"     → círculo (apoyo) con borde más oscuro.
            * "major_arc"   → arco grueso tipo ∩ (usa draw_arc).
            * "minor_bar"   → cápsula horizontal (usa draw_capsule).
            * "ret_bracket" → cuarto de arco (parecido a ']') (usa draw_arc).
            * (otro)        → rectángulo de relleno.
        - "size": tuple[int, int] → (ancho, alto) de la surface base.
        - "fill": tuple[int,int,int] | tuple[int,int,int,int] → color principal (RGB/RGBA).

    Retorna
    -------
    pygame.Surface
        Surface del tamaño `adef["size"]` con el artefacto ya dibujado (fondo transparente).

    Dependencias
    ------------
    - `draw_arc(surface, color, rect, start_deg, end_deg, width=...)`
    - `draw_capsule(surface, color_fill, rect, radius, ...)`
    (deben estar importadas en el módulo que use esta función).
    """
    kind = adef["kind"]
    w, h = adef["size"]
    fill = adef["fill"]

    surf = pygame.Surface((w, h), pygame.SRCALPHA)

    if kind == "grid_x":
        rect = pygame.Rect(0, 0, w, h)
        pygame.draw.rect(surf, fill, rect)
        line_col = (max(fill[0] - 40, 0), max(fill[1] - 40, 0), max(fill[2] - 40, 0))
        pygame.draw.line(surf, line_col, (0, 0), (w, h), 6)
        pygame.draw.line(surf, line_col, (w, 0), (0, h), 6)
        pygame.draw.rect(surf, (50, 50, 50), rect, 2)

    elif kind == "support":
        r = min(w, h) // 2 - 1
        pygame.draw.circle(surf, fill, (w // 2, h // 2), r)
        pygame.draw.circle(surf, (80, 60, 40), (w // 2, h // 2), r, 2)

    elif kind == "major_arc":
        # Arco ∩: 20°→160° dentro de un rectángulo acolchado
        pad = 6
        arc_rect = pygame.Rect(pad, pad, w - 2 * pad, h - 2 * pad)
        draw_arc(surf, fill, arc_rect, start_deg=20, end_deg=160, width=12)

    elif kind == "minor_bar":
        # Barra/cápsula horizontal
        rect = pygame.Rect(0, 0, w, h)
        draw_capsule(surf, fill, rect, radius=h // 2, color_edge=(70, 75, 85))

    elif kind == "ret_bracket":
        # Cuarto de arco (parecido a ']'): 270°→360°
        pad = 4
        arc_rect = pygame.Rect(pad, pad, w - 2 * pad, h - 2 * pad)
        draw_arc(surf, fill, arc_rect, start_deg=270, end_deg=360, width=8)

    else:
        pygame.draw.rect(surf, fill, pygame.Rect(0, 0, w, h))

    return surf


def build_surface_from_item(item: Dict[str, Any]) -> pygame.Surface:
    """
    Crea la Surface correspondiente a un ítem de la paleta.

    Parámetros
    ----------
    item : dict
        Definición del ítem. Claves relevantes:
        - "family": str → "tooth" o "artifact".
        - Para "tooth": ver `render_tooth` (usa shape/base/fill/edge).
        - Para "artifact": ver `render_artifact` (usa kind/size/fill).

    Retorna
    -------
    pygame.Surface
        - Surface con el diente/artefacto renderizado.
        - Si `item` no es válido (o es una "section"), retorna una Surface 1×1 transparente
          para evitar crashear la UI.
    """
    fam = item.get("family")
    if fam == "tooth":
        return render_tooth(item)
    if fam == "artifact":
        return render_artifact(item)
    # Si viniera una "section" por error devolvemos un surface vacío para evitar crashear
    return pygame.Surface((1, 1), pygame.SRCALPHA)

