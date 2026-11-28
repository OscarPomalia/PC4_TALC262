"""
Módulo: ventanas_sec.py
Curso: Teoría de Autómatas, Lenguajes y Computación (CC321-A) - FC-UNI.

Descripción:
    Define las ventanas secundarias de la Pregunta 1:
      - VentanaEditorGramatica: Permite escribir o editar reglas GLC en un Text.
      - VentanaArbolDerivacion: Visualiza el nltk.Tree mediante CanvasFrame y
        TreeWidget con barras de desplazamiento y resumen de reglas aplicadas.
"""

import tkinter as tk
from tkinter import messagebox, scrolledtext
from typing import Callable, List

from nltk import Tree
from nltk.draw.tree import TreeWidget
from nltk.draw.util import CanvasFrame


class VentanaEditorGramatica:
    """
    Ventana modal opcional que permite escribir las reglas de la gramática
    directamente en un componente Text y cargarlas en memoria.

    Atributos:
        ventana (tk.Toplevel): Ventana secundaria modal.
        txt_reglas (scrolledtext.ScrolledText): Área multilínea de edición.
        callback_cargar (Callable[[str], None]): Función invocada al confirmar.
    """

    def __init__(
        self,
        master: tk.Tk,
        texto_inicial: str,
        callback_cargar: Callable[[str], None],
    ) -> None:
        """
        Construye el editor manual de reglas GLC.

        Args:
            master (tk.Tk): Ventana principal padre.
            texto_inicial (str): Reglas precargadas (si ya existe una gramática).
            callback_cargar (Callable[[str], None]): Callback para cargar en modelo.
        """
        self.callback_cargar = callback_cargar
        self.ventana = tk.Toplevel(master)
        self.ventana.title("Escribir Gramática Libre de Contexto")
        self.ventana.geometry("540x400")
        self.ventana.transient(master)
        self.ventana.grab_set()

        ayuda = (
            "Escriba una producción por línea (admite formato clásico o NLTK):\n"
            "  Clásico:  S -> aSa | bSb | a | b | ε\n"
            "  NLTK:     E -> E '+' T | E '-' T | T"
        )
        tk.Label(self.ventana, text=ayuda, justify=tk.LEFT, font=("Segoe UI", 9)).pack(
            padx=12, pady=(10, 4), anchor="w"
        )

        self.txt_reglas = scrolledtext.ScrolledText(
            self.ventana, font=("Consolas", 11), width=56, height=13
        )
        self.txt_reglas.pack(padx=12, pady=6, fill=tk.BOTH, expand=True)
        self.txt_reglas.insert(
            "1.0", texto_inicial if texto_inicial else "S -> aSa | bSb | a | b | ε\n"
        )

        barra = tk.Frame(self.ventana)
        barra.pack(pady=10)
        tk.Button(
            barra,
            text="Cargar a Memoria",
            width=18,
            font=("Segoe UI", 10, "bold"),
            command=self._cargar,
        ).pack(side=tk.LEFT, padx=8)
        tk.Button(
            barra, text="Cancelar", width=12, command=self.ventana.destroy
        ).pack(side=tk.LEFT, padx=8)

    def _cargar(self) -> None:
        """Envía el texto editado al controlador y cierra la ventana si es válido."""
        contenido = self.txt_reglas.get("1.0", tk.END).strip()
        try:
            self.callback_cargar(contenido)
            self.ventana.destroy()
        except Exception as err:
            messagebox.showerror("Error en la gramática", str(err))


class VentanaArbolDerivacion:
    """
    Ventana encargada de renderizar gráficamente el Árbol de Derivación
    correspondiente a la última cadena generada utilizando NLTK.

    Atributos:
        ventana (tk.Toplevel): Ventana secundaria de visualización.
        _canvas_frame (CanvasFrame): Contenedor gráfico provisto por NLTK.
        _widget_arbol (TreeWidget): Representación visual del nltk.Tree.
    """

    def __init__(
        self,
        master: tk.Tk,
        cadena: str,
        arbol: Tree,
        reglas_usadas: List[str],
    ) -> None:
        """
        Inicializa la ventana y dibuja el árbol de derivación junto con el
        resumen de reglas aplicadas.

        Args:
            master (tk.Tk): Ventana principal padre.
            cadena (str): Cadena terminal generada.
            arbol (Tree): Objeto nltk.Tree de la derivación.
            reglas_usadas (List[str]): Lista de producciones aplicadas en orden.
        """
        self.ventana = tk.Toplevel(master)
        self.ventana.title(f"Árbol de Derivación — {cadena}")
        self.ventana.geometry("760x560")

        cabecera = tk.Frame(self.ventana, bg="#eef2f7", pady=8)
        cabecera.pack(fill=tk.X)
        tk.Label(
            cabecera,
            text=f"Cadena generada:  {cadena}   ({len(reglas_usadas)} pasos de derivación)",
            font=("Consolas", 12, "bold"),
            bg="#eef2f7",
            fg="#1a365d",
        ).pack()

        marco_canvas = tk.Frame(self.ventana)
        marco_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 6))

        self._canvas_frame = CanvasFrame(marco_canvas, width=700, height=390)
        canvas = self._canvas_frame.canvas()

        self._widget_arbol = TreeWidget(
            canvas,
            arbol,
            node_font=("Arial", 12, "bold"),
            leaf_font=("Consolas", 12, "bold"),
            node_color="#1b365d",
            leaf_color="#0f6b3a",
            line_color="#444444",
            xspace=26,
            yspace=26,
        )
        self._canvas_frame.add_widget(self._widget_arbol, 25, 20)

        scroll_y = tk.Scrollbar(marco_canvas, orient=tk.VERTICAL, command=canvas.yview)
        scroll_x = tk.Scrollbar(
            marco_canvas, orient=tk.HORIZONTAL, command=canvas.xview
        )
        canvas.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self._canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        bbox = canvas.bbox("all")
        if bbox:
            canvas.configure(
                scrollregion=(bbox[0] - 20, bbox[1] - 20, bbox[2] + 30, bbox[3] + 30)
            )

        resumen = "  |  ".join(reglas_usadas)
        tk.Label(
            self.ventana,
            text=f"Reglas aplicadas: {resumen}",
            font=("Consolas", 9),
            wraplength=720,
            justify=tk.LEFT,
            fg="#334155",
        ).pack(padx=12, pady=(2, 6), anchor="w")

        tk.Button(
            self.ventana, text="Cerrar", width=14, command=self.ventana.destroy
        ).pack(pady=(0, 10))