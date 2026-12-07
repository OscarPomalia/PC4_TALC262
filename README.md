# Práctica Calificada 4 (Parte B) — Teoría de Autómatas, Lenguajes y Computación (CC321-A)

**Universidad Nacional de Ingeniería — Facultad de Ciencias (FC-UNI)**  
**Ciclo:** 2026-II  
**Docente:** Víctor Melchor  

## Integrantes del Grupo
* Oscar Alberto Pomalia Suyo (`20240385I`)
* Adriel Espinoza (`20243502F`)
* Brian La Torre (`20240398C`)
* Sebastian De la Cruz (`20242054J`)

---

## Estructura del Proyecto

El proyecto está organizado de forma modular siguiendo Programación Orientada a Objetos (POO), separando los modelos gramaticales, los algoritmos formales y las interfaces gráficas en `tkinter`:

```text
PC4_TALC262/
├── pregunta1/
│   ├── modelo_glc.py           # Clase GramaticaGLC (carga, normalización NLTK, alturas mínimas, derivación)
│   ├── ventanas_sec.py         # Clases VentanaEditorGramatica y VentanaArbolDerivacion
│   ├── gui_generador.py        # Clase AplicacionGeneradorGUI (ventana principal Figura 1)
│   ├── main.py                 # Punto de entrada ejecutable
│   └── gramaticas/             # palindromos.txt, aritmetica.txt, balanceados.txt
├── pregunta2/
│   ├── gramatica.py            # Clase GramaticaFormal (cuádrupla G = (ΣT, ΣN, S, P) y JSON)
│   ├── eliminador.py           # Clases EliminadorSimbolosInutiles y ResultadoEliminacion
│   ├── gui_limpieza.py         # Clase AplicacionLimpiezaGUI (3 paneles encadenados G → G1 → G2)
│   ├── main.py                 # Punto de entrada ejecutable
│   └── gramaticas/             # prueba1_ejemplo.txt, prueba2_dependencia.txt, prueba3_final252.txt
├── Informe Técnico PC4 - Teoría de Autómatas, Lenguajes y Computación.pdf
├── requirements.txt            # Dependencias (nltk>=3.8)
├── .gitignore                  # Reglas en UTF-8 para excluir __pycache__ y archivos temporales
└── README.md
```

---

## Instalación y Ejecución

1. **Instalar dependencias** (`tkinter` viene integrado con Python en Windows):
   ```bash
   pip install -r requirements.txt
   ```

2. **Ejecutar la Pregunta 1 (Generador de Cadenas y Árbol de Derivación):**
   ```bash
   python pregunta1/main.py
   ```
   * Use **Leer Gramatica** para cargar cualquiera de los archivos en `pregunta1/gramaticas/` (soporta sintaxis clásica `S -> aSa | ε` y sintaxis NLTK `E -> E '+' T`).
   * Opcionalmente use **Escribir reglas manualmente...** para ingresar o editar reglas en un cuadro `Text`.
   * Presione **Generar Cadena** y luego **Árbol de Derivación** para visualizar el `nltk.Tree` con el listado de reglas aplicadas.

3. **Ejecutar la Pregunta 2 (Eliminación de Variables Inútiles):**
   ```bash
   python pregunta2/main.py
   ```
   * Use **1. Cargar Gramática (.txt / .json)** para abrir un archivo de `pregunta2/gramaticas/`.
   * Ejecute **2. Eliminar No Generativos (G → G1)** y luego **3. Eliminar No Alcanzables (G1 → G2)** (o **Ejecutar Ambos**). La salida `G1` del Paso 1 se utiliza estrictamente como entrada del Paso 2.

---

## Casos de Prueba Incluidos

### Pregunta 1 (`pregunta1/gramaticas/`)
* `palindromos.txt`: Palíndromos sobre `{a, b}` con producción vacía `ε`.
* `aritmetica.txt`: Expresiones aritméticas con recursividad por la izquierda y paréntesis.
* `balanceados.txt`: Paréntesis balanceados con terminal `a`.

### Pregunta 2 (`pregunta2/gramaticas/`)
* `prueba1_ejemplo.txt`: Ejemplo exacto del enunciado (gramática sin símbolos inútiles).
* `prueba2_dependencia.txt`: Demuestra por qué el orden es obligatorio: al eliminar `B` (no generativo) en `G1`, la variable `D` se desconecta y se elimina en `G2` junto con `C` y los terminales `{b, c, d}`.
* `prueba3_final252.txt`: Caso del Examen Final 2025-II (elimina `C` en `G1` y `B` en `G2`).