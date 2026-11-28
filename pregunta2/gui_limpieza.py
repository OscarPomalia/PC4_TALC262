"""
Módulo: gui_limpieza.py
Curso: Teoría de Autómatas, Lenguajes y Computación (CC321-A) - FC-UNI.

Descripción:
    Interfaz gráfica en Tkinter de tres paneles paralelos que garantiza el
    encadenamiento secuencial obligatorio:
      Panel 1: Lectura del archivo y cuádrupla de entrada G.
      Panel 2: Eliminación de símbolos no generativos (G -> G1).
      Panel 3: Eliminación de símbolos no alcanzables sobre G1 (G1 -> G2).
"""

import json
import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from typing import Optional

from eliminador import EliminadorSimbolosInutiles, ResultadoEliminacion
from gramatica import GramaticaFormal


class AplicacionLimpiezaGUI:
    """
    Vista y controlador principal para la eliminación de símbolos inútiles.

    Atributos:
        root (tk.Tk): Ventana raíz de Tkinter.
        gramatica_entrada (Optional[GramaticaFormal]): Gramática original G.
        resultado_paso1 (Optional[ResultadoEliminacion]): Resultado del Paso 1 (G1).
        resultado_paso2 (Optional[ResultadoEliminacion]): Resultado del Paso 2 (G2).
    """

    def __init__(self) -> None:
        """Inicializa la ventana de tres columnas y los botones encadenados."""
        self.root = tk.Tk()
        self.root.title("Eliminación de Variables Inútiles en GLC — PC4 (CC321-A)")
        self.root.geometry("1220x640")
        self.root.configure(bg="#f4f6f9")

        self.gramatica_entrada: Optional[GramaticaFormal] = None
        self.resultado_paso1: Optional[ResultadoEliminacion] = None
        self.resultado_paso2: Optional[ResultadoEliminacion] = None

        self._construir_interfaz()

    def _construir_interfaz(self) -> None:
        """Construye la barra superior de acciones y los tres paneles de salida."""
        barra = tk.Frame(self.root, bg="#1b365d", pady=10, padx=12)
        barra.pack(fill=tk.X)

        estilo = {
            "font": ("Segoe UI", 10, "bold"),
            "padx": 10,
            "pady": 4,
            "cursor": "hand2",
        }

        tk.Button(
            barra,
            text="1. Cargar Gramática (.txt / .json)",
            command=self.cargar_archivo,
            bg="#ffffff",
            **estilo,
        ).pack(side=tk.LEFT, padx=5)

        self.btn_paso1 = tk.Button(
            barra,
            text="2. Eliminar No Generativos (G → G1)",
            command=self.ejecutar_paso1,
            bg="#ffe082",
            state=tk.DISABLED,
            **estilo,
        )
        self.btn_paso1.pack(side=tk.LEFT, padx=5)

        self.btn_paso2 = tk.Button(
            barra,
            text="3. Eliminar No Alcanzables (G1 → G2)",
            command=self.ejecutar_paso2,
            bg="#a5d6a7",
            state=tk.DISABLED,
            **estilo,
        )
        self.btn_paso2.pack(side=tk.LEFT, padx=5)

        self.btn_todo = tk.Button(
            barra,
            text="Ejecutar Ambos",
            command=self.ejecutar_todo,
            bg="#90caf9",
            state=tk.DISABLED,
            **estilo,
        )
        self.btn_todo.pack(side=tk.LEFT, padx=5)

        self.btn_guardar = tk.Button(
            barra,
            text="Guardar G2",
            command=self.guardar_resultado,
            bg="#e0e0e0",
            state=tk.DISABLED,
            **estilo,
        )
        self.btn_guardar.pack(side=tk.RIGHT, padx=5)

        contenedor = tk.Frame(self.root, bg="#f4f6f9")
        contenedor.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        for col in range(3):
            contenedor.columnconfigure(col, weight=1)
        contenedor.rowconfigure(0, weight=1)

        self.txt_entrada = self._crear_panel(contenedor, "Entrada: Gramática G", 0)
        self.txt_paso1 = self._crear_panel(
            contenedor, "Paso 1: Sin No Generativos (G1)", 1
        )
        self.txt_paso2 = self._crear_panel(
            contenedor, "Paso 2: Sin No Alcanzables (G2 Final)", 2
        )

        self.lbl_estado = tk.Label(
            self.root,
            text="Cargue un archivo .txt o .json con la gramática para iniciar.",
            font=("Segoe UI", 9),
            bg="#dce3ec",
            anchor="w",
            padx=12,
            pady=4,
        )
        self.lbl_estado.pack(side=tk.BOTTOM, fill=tk.X)

    @staticmethod
    def _crear_panel(padre: tk.Frame, titulo: str, col: int) -> scrolledtext.ScrolledText:
        """Crea un LabelFrame con ScrolledText de solo lectura."""
        marco = tk.LabelFrame(
            padre,
            text=titulo,
            font=("Segoe UI", 10, "bold"),
            bg="#f4f6f9",
            fg="#1b365d",
            padx=6,
            pady=6,
        )
        marco.grid(row=0, column=col, sticky="nsew", padx=5)
        caja = scrolledtext.ScrolledText(
            marco, font=("Consolas", 10), wrap=tk.WORD, state=tk.DISABLED
        )
        caja.pack(fill=tk.BOTH, expand=True)
        return caja

    @staticmethod
    def _escribir_panel(caja: scrolledtext.ScrolledText, texto: str) -> None:
        """Actualiza el contenido de un panel ScrolledText de manera segura."""
        caja.config(state=tk.NORMAL)
        caja.delete("1.0", tk.END)
        caja.insert("1.0", texto)
        caja.config(state=tk.DISABLED)

    def cargar_archivo(self) -> None:
        """Lee la gramática desde disco y despliega su cuádrupla y diccionario."""
        carpeta_inicial = os.path.join(os.path.dirname(__file__), "gramaticas")
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo de Gramática (.txt / .json)",
            initialdir=carpeta_inicial if os.path.isdir(carpeta_inicial) else None,
            filetypes=[
                ("Gramáticas (*.txt, *.json)", "*.txt *.json"),
                ("Todos los archivos", "*.*"),
            ],
        )
        if not ruta:
            return
        try:
            g = GramaticaFormal.desde_archivo(ruta)
            self.gramatica_entrada = g
            self.resultado_paso1 = None
            self.resultado_paso2 = None

            dicc_str = json.dumps(g.a_diccionario(), indent=2, ensure_ascii=False)
            self._escribir_panel(
                self.txt_entrada,
                f"{g.formatear_cuadrupla('G')}\n\n--- Diccionario leído ---\n{dicc_str}",
            )
            self._escribir_panel(self.txt_paso1, "Pendiente de ejecutar Paso 1...")
            self._escribir_panel(
                self.txt_paso2, "Ejecute primero el Paso 1 (G → G1)..."
            )

            self.btn_paso1.config(state=tk.NORMAL)
            self.btn_todo.config(state=tk.NORMAL)
            self.btn_paso2.config(state=tk.DISABLED)
            self.btn_guardar.config(state=tk.DISABLED)
            self.lbl_estado.config(text=f"Archivo cargado: {os.path.basename(ruta)}")
        except Exception as err:
            messagebox.showerror("Error al cargar gramática", str(err))

    def ejecutar_paso1(self) -> None:
        """Ejecuta el Algoritmo 1 (eliminación de no generativos) sobre G -> G1."""
        if not self.gramatica_entrada:
            return
        self.resultado_paso1 = EliminadorSimbolosInutiles.eliminar_no_generativos(
            self.gramatica_entrada
        )
        self.resultado_paso2 = None

        self._escribir_panel(
            self.txt_paso1,
            self.resultado_paso1.formatear_reporte(
                "ELIMINACIÓN DE SÍMBOLOS NO GENERATIVOS", "G1"
            ),
        )
        self._escribir_panel(
            self.txt_paso2, "Listo para ejecutar el Paso 2 tomando G1 como entrada..."
        )
        self.btn_paso2.config(state=tk.NORMAL)
        self.btn_guardar.config(state=tk.DISABLED)
        self.lbl_estado.config(
            text="Paso 1 completado (G → G1). Ahora ejecute el Paso 2 sobre G1."
        )

    def ejecutar_paso2(self) -> None:
        """Ejecuta el Algoritmo 2 (eliminación de no alcanzables) sobre G1 -> G2."""
        if not self.resultado_paso1:
            messagebox.showwarning(
                "Secuencia requerida", "Primero debe ejecutar el Paso 1."
            )
            return

        g1 = self.resultado_paso1.gramatica_resultante
        self.resultado_paso2 = EliminadorSimbolosInutiles.eliminar_no_alcanzables(g1)

        self._escribir_panel(
            self.txt_paso2,
            self.resultado_paso2.formatear_reporte(
                "ELIMINACIÓN DE SÍMBOLOS NO ALCANZABLES", "G2"
            ),
        )
        self.btn_guardar.config(state=tk.NORMAL)
        self.lbl_estado.config(
            text="Limpieza completada: G → G1 → G2 (gramática sin símbolos inútiles)."
        )

    def ejecutar_todo(self) -> None:
        """Ejecuta secuencialmente G -> G1 y luego G1 -> G2."""
        self.ejecutar_paso1()
        self.ejecutar_paso2()

    def guardar_resultado(self) -> None:
        """Guarda la gramática limpia final G2 en formato diccionario JSON/TXT."""
        if not self.resultado_paso2:
            return
        ruta = filedialog.asksaveasfilename(
            title="Guardar Gramática Limpia G2",
            defaultextension=".txt",
            filetypes=[("Archivo de texto", "*.txt"), ("Archivo JSON", "*.json")],
        )
        if not ruta:
            return
        with open(ruta, "w", encoding="utf-8") as archivo:
            json.dump(
                self.resultado_paso2.gramatica_resultante.a_diccionario(),
                archivo,
                indent=2,
                ensure_ascii=False,
            )
        messagebox.showinfo("Guardado", f"Gramática G2 guardada en:\n{ruta}")

    def ejecutar(self) -> None:
        """Inicia el bucle principal de eventos de Tkinter."""
        self.root.mainloop()