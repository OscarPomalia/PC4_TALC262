"""
Módulo: main.py (Pregunta 2)
Curso: Teoría de Autómatas, Lenguajes y Computación (CC321-A) - FC-UNI.

Descripción:
    Punto de entrada principal de la Aplicación 2: Eliminación de Variables
    Inútiles en Gramáticas Libres de Contexto.
"""

from gui_limpieza import AplicacionLimpiezaGUI


def main() -> None:
    """Instancia y lanza la aplicación gráfica de la Pregunta 2."""
    app = AplicacionLimpiezaGUI()
    app.ejecutar()


if __name__ == "__main__":
    main()