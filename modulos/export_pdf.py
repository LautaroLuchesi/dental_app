from __future__ import annotations
import os, tempfile, pygame
from pathlib import Path

# PDF (opcional)
try:
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.utils import ImageReader
    _HAS_REPORTLAB = True
except Exception:
    _HAS_REPORTLAB = False

from typing import Optional, Sequence

# Opcional: PDF (reportlab) y JPG (Pillow) pueden no estar instalados.
try:
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.utils import ImageReader
    _HAS_REPORTLAB = True
except Exception:
    _HAS_REPORTLAB = False


def _asksave_multi(title: str, defname: str) -> Optional[str]:
    """
    Muestra un diálogo nativo **Guardar como…** que permite elegir
    carpeta y formato de archivo (PDF/PNG/JPEG).

    Parámetros
    ----------
    title : str
        Título del diálogo (ej.: "Guardar como…").
    defname : str
        Nombre de archivo sugerido (puede incluir extensión, p. ej. "composicion.pdf").

    Retorna
    -------
    str | None
        Ruta completa elegida por el usuario (incluye la extensión),
        o `None` si canceló el diálogo.

    Requisitos
    ----------
    Usa `tkinter` (stdlib). Si empaquetás con PyInstaller, incluí:
    `--hidden-import tkinter`.
    """
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk(); root.withdraw()
        path = filedialog.asksaveasfilename(
            title=title,
            initialfile=defname,
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf"), ("PNG", "*.png"), ("JPEG", "*.jpg;*.jpeg")],
        )
        root.destroy()
        return path or None
    except Exception:
        return None


def _compose_surface(
    mouth_surf: Optional[pygame.Surface],
    mouth_rect: Optional[pygame.Rect],
    mouth_area_rect: pygame.Rect,
    sprites: Sequence[object],
) -> pygame.Surface:
    """
    Renderiza la composición (boca + sprites) en una Surface nueva
    con el tamaño exacto del área de la boca.

    Parámetros
    ----------
    mouth_surf : pygame.Surface | None
        Imagen de la boca ya cargada/escalada. Si es `None`, no se pinta fondo de boca.
    mouth_rect : pygame.Rect | None
        Posición absoluta de `mouth_surf` dentro de la ventana. Si es `None`, se ignora.
    mouth_area_rect : pygame.Rect
        Rect del “marco” de la boca en coordenadas de ventana.
    sprites : Sequence[object]
        Colección de objetos con atributos:
        - `image : pygame.Surface`
        - `rect  : pygame.Rect`
        (p. ej. tus `Placeable`).

    Retorna
    -------
    pygame.Surface
        Surface nueva con la composición ya bliteada lista para guardar/exportar.
    """
    surf = pygame.Surface((mouth_area_rect.width, mouth_area_rect.height), pygame.SRCALPHA)

    # Boca (si existe)
    if mouth_surf is not None and mouth_rect is not None:
        surf.blit(
            mouth_surf,
            (mouth_rect.x - mouth_area_rect.x, mouth_rect.y - mouth_area_rect.y),
        )

    # Sprites colocados por el usuario
    for sp in sprites:
        surf.blit(
            sp.image,
            (sp.rect.x - mouth_area_rect.x, sp.rect.y - mouth_area_rect.y),
        )
    return surf


def _save_surface_to_path(surf: pygame.Surface, path: str) -> None:
    """
    Guarda `surf` en `path` detectando el formato por la extensión.

    Parámetros
    ----------
    surf : pygame.Surface
        La imagen ya compuesta (de `_compose_surface`).
    path : str
        Ruta de salida elegida por el usuario (incluye extensión).

    Formatos soportados
    -------------------
    - **.pdf**: usa ReportLab. Si no está disponible, guarda PNG paralelo y avisa.
    - **.png**: guarda directamente con `pygame.image.save`.
    - **.jpg/.jpeg**: convierte a PNG temporal y lo pasa a JPEG con Pillow (PIL).
    - Cualquier otra extensión: *fallback* a PNG cambiando la extensión.

    Notas
    -----
    - Para JPG se descarta el canal alfa (se convierte a RGB).
    - En PDF se incrusta la imagen a tamaño 1:1 (página = tamaño de `surf`).
    """
    ext = Path(path).suffix.lower()

    if ext == ".pdf":
        if not _HAS_REPORTLAB:
            alt = str(Path(path).with_suffix(".png"))
            pygame.image.save(surf, alt)
            print(f"[WARN] reportlab no está; guardé PNG en {alt}")
            return

        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
            tmp_path = tmp.name
        pygame.image.save(surf, tmp_path)
        w, h = surf.get_size()
        pdf = Canvas(path, pagesize=(w, h))
        pdf.drawImage(ImageReader(tmp_path), 0, 0, width=w, height=h)
        pdf.showPage(); pdf.save()
        os.remove(tmp_path)
        print(f"[OK] PDF -> {path}")
        return

    if ext == ".png":
        pygame.image.save(surf, path)
        print(f"[OK] PNG -> {path}")
        return

    if ext in (".jpg", ".jpeg"):
        try:
            from PIL import Image  # Pillow
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                tmp_path = tmp.name
            pygame.image.save(surf, tmp_path)
            Image.open(tmp_path).convert("RGB").save(path, quality=95)
            os.remove(tmp_path)
            print(f"[OK] JPG -> {path}")
            return
        except Exception as e:
            print("[ERR] JPG:", e)

    # Extensión desconocida -> PNG
    alt = str(Path(path).with_suffix(".png"))
    pygame.image.save(surf, alt)
    print(f"[FALLBACK] PNG -> {alt}")


def export_any(
    mouth_surf: Optional[pygame.Surface],
    mouth_rect: Optional[pygame.Rect],
    mouth_area_rect: pygame.Rect,
    sprites: Sequence[object],
    defname: str = "composicion.pdf",
) -> None:
    """
    Abre un diálogo “Guardar como…” para elegir **carpeta y formato** (PDF/PNG/JPG)
    y guarda la composición.

    Parámetros
    ----------
    mouth_surf : pygame.Surface | None
        Imagen de la boca (puede ser `None` si no hay).
    mouth_rect : pygame.Rect | None
        Rect absoluto de la boca (o `None` si no hay).
    mouth_area_rect : pygame.Rect
        Área de la boca; define el tamaño de salida.
    sprites : Sequence[object]
        Objetos colocables con `.image` y `.rect`.
    defname : str, opcional
        Nombre sugerido en el diálogo (por defecto "composicion.pdf").

    Efectos
    -------
    - Si el usuario **cancela**, no se guarda nada e imprime `[CANCEL]`.
    - Si elige una ruta, compone y guarda en el formato de la **extensión** elegida.

    Requisitos
    ----------
    - `tkinter` para el diálogo (agregar `--hidden-import tkinter` en PyInstaller si usás one-file).
    - `reportlab` para PDF (opcional).
    - `Pillow` para JPG (opcional).
    """
    path = _asksave_multi("Guardar como…", defname)
    if not path:
        print("[CANCEL] Guardado cancelado")
        return

    surf = _compose_surface(mouth_surf, mouth_rect, mouth_area_rect, sprites)
    _save_surface_to_path(surf, path)

