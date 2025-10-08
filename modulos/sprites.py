import pygame
from typing import Tuple

class Placeable:
    """
    Elemento colocable basado en una Surface, con **escala** y **rotación** aplicadas
    sobre una imagen base inmutable (`base`). Siempre mantiene el **centro** al
    retransformar y actualiza `image` y `rect` en consecuencia.

    Atributos
    ---------
    base : pygame.Surface
        Imagen original sin transformar. No se modifica.
    scale : float
        Factor de escala actual. Se limita al rango [0.3, 3.0].
    angle : float
        Rotación absoluta en grados, normalizada a [0, 360).
        (Sentido antihorario de Pygame; se usa signo negativo en `rotozoom`
        para que valores positivos roten “a la derecha” según tu UI.)
    image : pygame.Surface
        Resultado de aplicar `scale` y `angle` sobre `base`.
    rect : pygame.Rect
        Bounding box de `image`. Su centro se preserva al transformar.

    Notas
    -----
    - Orden de transformación: primero **escala**, luego **rotación**.
      Esto minimiza artefactos de remuestreo.
    - Para rotaciones “relativas”, hacé: `set_angle(self.angle + delta)`.
    """

    def __init__(
        self,
        surf: pygame.Surface,
        center: Tuple[int, int],
        scale: float = 1.0,
        angle: float = 0.0,
    ) -> None:
        """
        Parámetros
        ----------
        surf : pygame.Surface
            Imagen base (no se altera). Debe tener tamaño > 0.
        center : (int, int)
            Centro inicial (x, y) donde posicionar el rect.
        scale : float, opcional
            Escala inicial. 1.0 = tamaño original.
        angle : float, opcional
            Ángulo inicial en grados (positivo = derecha en tu UI).
        """
        self.base = surf
        self.scale = scale
        self.angle = angle
        self.image = self._transform()
        self.rect = self.image.get_rect(center=center)

    def _transform(self) -> pygame.Surface:
        """
        Aplica la transformación a `base` y devuelve una nueva Surface.

        Orden:
        1) Escala suave (`smoothscale`), evitando dimensiones 0.
        2) Rotación con `rotozoom` (usando -angle para alinear con tu convención).

        Retorna
        -------
        pygame.Surface
            La imagen transformada.
        """
        img = self.base
        if self.scale != 1.0:
            w, h = img.get_size()
            img = pygame.transform.smoothscale(
                img,
                (max(1, int(w * self.scale)), max(1, int(h * self.scale))),
            )
        if self.angle:
            img = pygame.transform.rotozoom(img, -self.angle, 1.0)
        return img

    def set_scale(self, s: float) -> None:
        """
        Fija la **escala absoluta** y retransforma preservando el centro.

        Parámetros
        ----------
        s : float
            Nueva escala. Se limita al rango [0.3, 3.0].

        Efectos
        -------
        - Actualiza `scale`, `image` y `rect` (con el mismo centro).
        - Para escalar relativamente, usá `set_scale(self.scale + delta)`.
        """
        self.scale = max(0.3, min(3.0, s))
        c = self.rect.center
        self.image = self._transform()
        self.rect = self.image.get_rect(center=c)

    def set_angle(self, a: float) -> None:
        """
        Fija el **ángulo absoluto** y retransforma preservando el centro.

        Parámetros
        ----------
        a : float
            Nuevo ángulo en grados. Se normaliza a [0, 360).

        Efectos
        -------
        - Actualiza `angle`, `image` y `rect` (con el mismo centro).
        - Para rotar relativamente, usá `set_angle(self.angle + delta)`.
        """
        self.angle = (a + 360.0) % 360.0
        c = self.rect.center
        self.image = self._transform()
        self.rect = self.image.get_rect(center=c)

