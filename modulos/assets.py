from modulos.config import ASSETS_MOUTH  # "assets/mouth/mouth_bottom.png"
import os
import sys
import pygame
from typing import Tuple, Optional

# Se asume que ASSETS_MOUTH = "assets/mouth/mouth_bottom.png" (o similar)
# from config import ASSETS_MOUTH


def _resource_path(rel_path: str) -> str:
    """
    Resuelve una ruta de recurso (`rel_path`) que funcione en:
      - Ejecución normal con `python` (fuentes .py).
      - PyInstaller **one-folder** (exe + carpeta): archivos junto al .exe.
      - PyInstaller **one-file** (exe único): archivos extraídos en `_MEIPASS`.

    Parámetros
    ----------
    rel_path : str
        Ruta *relativa* del recurso dentro del proyecto (p.ej. "assets/mouth/mouth_bottom.png").

    Devuelve
    --------
    str
        Ruta absoluta en el sistema de archivos hacia ese recurso, válida para `pygame.image.load`
        y otras APIs que esperan una ruta del sistema.

    Notas
    -----
    - En modo *frozen* (PyInstaller), `sys.frozen` es True.
      - **one-file**: PyInstaller extrae recursos en una carpeta temporal accesible en `sys._MEIPASS`.
      - **one-folder**: no hay `_MEIPASS`; los recursos están **junto al ejecutable** (`sys.executable`).
    - En modo normal (no frozen), usamos el **directorio del archivo actual** (`__file__`).
    """
    if getattr(sys, "frozen", False):
        # Ejecutándose como binario generado por PyInstaller
        base = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    else:
        # Ejecutándose desde código fuente
        base = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base, rel_path)


def load_mouth(
    outer_rect: pygame.Rect,
    inner_pad: int = 12,
) -> Tuple[Optional[pygame.Surface], Optional[pygame.Rect]]:
    """
    Carga y escala la imagen de la "boca" para que quepa dentro de `outer_rect`
    respetando márgenes (`inner_pad`). Devuelve la Surface escalada y su Rect posicionado.

    Parámetros
    ----------
    outer_rect : pygame.Rect
        Rectángulo *contenedor* donde se dibuja la boca (generalmente el marco grande del lienzo).
    inner_pad : int, opcional (default=12)
        Padding interno (en px) que se reservará entre la imagen y los bordes de `outer_rect`.

    Devuelve
    --------
    (Surface | None, Rect | None)
        - `mouth` : `pygame.Surface` con la imagen escalada (o `None` si no se encontró el archivo).
        - `mouth_rect` : `pygame.Rect` con la posición donde debe blitearse (o `None` si no se pudo cargar).

    Comportamiento
    --------------
    1) Resuelve la ruta del asset con `_resource_path(ASSETS_MOUTH)`.
    2) Si el archivo no existe, imprime un WARNING y devuelve `(None, None)`.
    3) Si existe, lo carga con `convert_alpha()`.
    4) Calcula un factor de escala uniforme para que entre en (`outer_rect.width - 2*inner_pad`,
       `outer_rect.height - 2*inner_pad`) **sin** agrandar por encima del tamaño original.
    5) Centra horizontalmente y ubica el `mouth_rect.midtop` a `outer_rect.top + inner_pad`.

    Ejemplo
    -------
    >>> MOUTH_RECT = pygame.Rect(16, 16, 900, 650)
    >>> mouth, mouth_rect = load_mouth(MOUTH_RECT, inner_pad=12)
    >>> if mouth:
    ...     WIN.blit(mouth, mouth_rect.topleft)

    Notas
    -----
    - Asegurate de definir `ASSETS_MOUTH` (p.ej. "assets/mouth/mouth_bottom.png") y de que
      PyInstaller incluya la carpeta `assets` con `--add-data "assets;assets"`.
    """
    path = _resource_path(ASSETS_MOUTH)
    if not os.path.exists(path):
        print("[WARN] No se encontró la boca en:", path)
        return None, None

    mouth_img = pygame.image.load(path).convert_alpha()
    mw, mh = mouth_img.get_size()

    avail_w = outer_rect.width - inner_pad * 2
    avail_h = outer_rect.height - inner_pad * 2
    scale = min(avail_w / mw, avail_h / mh, 1.0)

    mouth = pygame.transform.smoothscale(
        mouth_img, (int(mw * scale), int(mh * scale))
    ).convert_alpha()

    mouth_rect = mouth.get_rect()
    mouth_rect.midtop = (outer_rect.centerx, outer_rect.top + inner_pad)

    return mouth, mouth_rect
