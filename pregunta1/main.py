"""
Módulo: main.py (Pregunta 1)
Curso: Teoría de Autómatas, Lenguajes y Computación (CC321-A) - FC-UNI.

Descripción:
    Punto de entrada principal de la Aplicación 1: Generador de Cadenas y
    Árbol de Derivación para Gramáticas Libres de Contexto.
"""

from gui_generador import AplicacionGeneradorGUI


def main() -> None:
    """Instancia y lanza la aplicación gráfica de la Pregunta 1."""
    app = AplicacionGeneradorGUI()
    app.ejecutar()


if __name__ == "__main__":
    main()