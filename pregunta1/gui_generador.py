"""
Módulo: gui_generador.py
Curso: Teoría de Autómatas, Lenguajes y Computación (CC321-A) - FC-UNI.

Descripción:
    Implementa la ventana principal de la Pregunta 1 respetando el diseño
    de la Figura 1 ("Generador de Cadenas"): tres botones principales a la
    izquierda y un componente Text multilínea a la derecha, junto con acceso
    al editor manual de reglas y barra de estado para usabilidad.
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox

from modelo_glc import GramaticaGLC
from ventanas_sec import VentanaArbolDerivacion, VentanaEditorGramatica


class AplicacionGeneradorGUI:
    """
    Vista y controlador principal del Generador de Cadenas para GLC.

    Atributos:
        root (tk.Tk): Ventana raíz de Tkinter.
        modelo (GramaticaGLC): Instancia del modelo gramatical NLTK.
        txt_cadena (tk.Text): Cuadro de texto multilínea para la cadena generada.
        lbl_estado (tk.Label): Barra inferior informativa del estado actual.
    """

    def __init__(self) -> None:
        """Configura la ventana principal e inicializa sus widgets."""
        self.root = tk.Tk()
        self.root.title("Generador de Cadenas")
        self.root.geometry("680x400")
        self.root.resizable(False, False)
        self.root.configure(bg="#f2f2f2")

        self.modelo = GramaticaGLC()
        self._construir_interfaz()

    def _construir_interfaz(self) -> None:
        """Crea los 3 botones principales y el componente Text según la Figura 1."""
        panel_izq = tk.Frame(self.root, bg="#f2f2f2")
        panel_izq.place(x=75, y=70)

        estilo_btn = {
            "width": 18,
            "height": 2,
            "font": ("Segoe UI", 12),
            "relief": tk.RAISED,
            "bd": 2,
            "bg": "#f5f5f5",
            "cursor": "hand2",
        }

        tk.Button(
            panel_izq,
            text="Leer Gramatica",
            command=self.accion_leer_gramatica,
            **estilo_btn,
        ).pack(pady=10)

        tk.Button(
            panel_izq,
            text="Generar Cadena",
            command=self.accion_generar_cadena,
            **estilo_btn,
        ).pack(pady=10)

        tk.Button(
            panel_izq,
            text="Árbol de Derivación",
            command=self.accion_mostrar_arbol,
            **estilo_btn,
        ).pack(pady=10)

        self.txt_cadena = tk.Text(
            self.root,
            width=26,
            height=3,
            font=("Consolas", 14, "bold"),
            bg="#e6e6e6",
            relief=tk.SUNKEN,
            bd=2,
            state=tk.DISABLED,
        )
        self.txt_cadena.place(x=345, y=150)

        # Opción secundaria para el requisito opcional de escribir reglas en Text
        tk.Button(
            self.root,
            text="Escribir reglas manualmente...",
            command=self.accion_abrir_editor,
            font=("Segoe UI", 9),
            bg="#e9ecef",
            cursor="hand2",
        ).place(x=345, y=240)

        self.lbl_estado = tk.Label(
            self.root,
            text="Estado: Ninguna gramática cargada.",
            font=("Segoe UI", 9),
            bg="#e0e0e0",
            anchor="w",
            padx=10,
            pady=3,
        )
        self.lbl_estado.pack(side=tk.BOTTOM, fill=tk.X)

    def _actualizar_caja_cadena(self, texto: str) -> None:
        """Actualiza de forma controlada el texto mostrado en el cuadro derecho."""
        self.txt_cadena.config(state=tk.NORMAL)
        self.txt_cadena.delete("1.0", tk.END)
        self.txt_cadena.insert("1.0", texto)
        self.txt_cadena.config(state=tk.DISABLED)

    def accion_leer_gramatica(self) -> None:
        """Abre un cuadro de diálogo para cargar una GLC desde un archivo .txt."""
        carpeta_inicial = os.path.join(os.path.dirname(__file__), "gramaticas")
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo de Gramática (.txt)",
            initialdir=carpeta_inicial if os.path.isdir(carpeta_inicial) else None,
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")],
        )
        if not ruta:
            return
        try:
            self.modelo.cargar_desde_archivo(ruta)
            total = len(self.modelo.cfg.productions()) if self.modelo.cfg else 0
            nombre = os.path.basename(ruta)
            self.lbl_estado.config(
                text=f"Gramática cargada: {nombre} ({total} producciones)."
            )
            self._actualizar_caja_cadena("")
            messagebox.showinfo(
                "Gramática Cargada",
                f"Se cargó '{nombre}' correctamente ({total} producciones).",
            )
        except Exception as err:
            messagebox.showerror("Error al leer archivo", str(err))

    def accion_abrir_editor(self) -> None:
        """Abre la ventana emergente con Text para escribir y cargar reglas."""

        def _al_cargar(texto: str) -> None:
            self.modelo.cargar_desde_texto(texto)
            total = len(self.modelo.cfg.productions()) if self.modelo.cfg else 0
            self.lbl_estado.config(
                text=f"Gramática cargada desde editor manual ({total} producciones)."
            )
            self._actualizar_caja_cadena("")

        VentanaEditorGramatica(self.root, self.modelo.texto_original, _al_cargar)

    def accion_generar_cadena(self) -> None:
        """Genera una nueva cadena aleatoria aplicando reglas de la gramática."""
        if not self.modelo.esta_cargada():
            messagebox.showwarning(
                "Sin gramática",
                "Primero presione 'Leer Gramatica' o escriba las reglas manualmente.",
            )
            return
        cadena, _ = self.modelo.generar_cadena()
        self._actualizar_caja_cadena(cadena)

    def accion_mostrar_arbol(self) -> None:
        """Abre la ventana del Árbol de Derivación para la última cadena obtenida."""
        if self.modelo.ultimo_arbol is None or self.modelo.ultima_cadena is None:
            messagebox.showwarning(
                "Sin cadena",
                "Primero presione 'Generar Cadena' para obtener una derivación.",
            )
            return
        VentanaArbolDerivacion(
            self.root,
            self.modelo.ultima_cadena,
            self.modelo.ultimo_arbol,
            self.modelo.ultimas_reglas,
        )

    def ejecutar(self) -> None:
        """Inicia el bucle principal de eventos de Tkinter."""
        self.root.mainloop()