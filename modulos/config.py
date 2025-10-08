import os


# ---------- Rutas ----------
ASSETS_DIR = os.path.join("assets")
ASSETS_MOUTH = os.path.join(ASSETS_DIR, "mouth", "mouth_bottom.png")


# ---------- Ventana / Layout ----------
WIN_W, WIN_H = 1280, 720
PALETTE_W = 260
MARGIN = 16


# ---------- Colores UI ----------
UI_BG = (50, 55, 65)
UI_BORDER = (90, 95, 110)
BG = (35, 40, 48)


# ---------- Colores dominio ----------
IVORYS = [(238, 238, 238), (236, 236, 236), (232, 232, 232), (228, 228, 228)]
GOLD = (201, 162, 39) # Rejilla
BROWN = (139, 94, 59) # Apoyo
MAJOR_BLUE = (88, 140, 230) # Conector mayor (azul acero)
DARK_STEEL = (138, 144, 153) # Conector menor (gris)
RET_MINT = (80, 220, 180) # Retenedor (verde menta)


# ---------- Teclas / Ayuda ----------
HELP_LINES = [
    "Controles:",
    "Click: colocar | Arrastrar: mover | Derecho: borrar |",
    "Q/A : escala  + / - |Z/X: rotar - / + ",
    "TAB: siguiente de la paleta |", "S: Guardar como...(PDF/PNG/JPG)|", 
    "C: limpiar | ESC: salir |"  "D: duplicar |",
]