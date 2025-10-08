## 🦷 DentalApp

DentalApp es una aplicación interactiva creada con Python + Pygame que permite componer visualmente dientes y artefactos protésicos sobre una boca base.
Está pensada para uso académico o demostrativo, facilitando el armado de esquemas dentales y la exportación de las composiciones a PDF, PNG o JPG.

---

## 📸 Características principales

Interfaz gráfica simple e intuitiva (basada en Pygame).

Paleta lateral con dientes y artefactos configurables.

Posibilidad de mover, rotar, escalar y duplicar piezas libremente.

Exportación del trabajo en varios formatos (PDF, PNG, JPG).

Guardado mediante un diálogo nativo “Guardar como…”.

---

## Requisitos

**Python 3.10+**

## Librerías:
```bash
pip install pygame reportlab pillow
```

(ReportLab para PDF y Pillow para JPG; son opcionales pero recomendadas.)

---

## Ejecución

Clonar o descargar la carpeta completa del proyecto (con /assets/ incluida).

Desde la terminal (o PowerShell) en el directorio raíz:

``` bash
python main.py
```

Si ya tenés el .exe compilado, simplemente hacé doble click en DentalApp.exe.

💡 Importante: asegurate de que la carpeta assets/ esté junto al ejecutable o al script.

---

🎮 Controles dentro de la app
Acción	Tecla / Botón
Salir	ESC
Guardar como…	S
Limpiar todas las piezas	C
Siguiente ítem de la paleta	TAB
Mover pieza	arrastrar con clic izquierdo
Eliminar pieza	clic derecho
Escalar + / -	Q / A o rueda del mouse
Rotar + / -	X / Z
Duplicar pieza	D

---

🧱 Compilación a .exe (Windows)

1: Crear entorno virtual y activar:
``` bash
python -m venv .venv
.venv\Scripts\activate
```
---
2: Instalar dependencias:
```bash
pip install -r requirements.txt
pip install pyinstaller
```
---
3: Generar el ejecutable:
```bash
pyinstaller -y --name DentalApp --windowed --add-data "assets;assets" --hidden-import tkinter main.py
```

4: El ejecutable estará en la carpeta /dist/DentalApp/.

---

## 📬 Contacto  
Lautaro Luchesi  
📧 lautaroluchesi00@gmail.com  
🔗 GitHub: lautaroLuchesi