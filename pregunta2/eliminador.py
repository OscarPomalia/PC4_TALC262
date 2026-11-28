"""
Módulo: eliminador.py
Curso: Teoría de Autómatas, Lenguajes y Computación (CC321-A) - FC-UNI.

Descripción:
    Implementa los dos algoritmos formales de la sesión 'Equivalencia Gramatical
    - Parte 1' para eliminar símbolos inútiles en orden estricto:
      1. Eliminación de símbolos no generativos (páginas 7 y 8) -> G1.
      2. Eliminación de símbolos no alcanzables (páginas 14 y 15) sobre G1 -> G2.
"""

from dataclasses import dataclass
from typing import List, Set, Tuple

from gramatica import GramaticaFormal


@dataclass
class ResultadoEliminacion:
    """
    Encapsula el resultado completo de una etapa de simplificación de GLC.

    Atributos:
        gramatica_resultante (GramaticaFormal): Gramática obtenida (G1 o G2).
        simbolos_eliminados (List[str]): Símbolos descartados en la etapa.
        reglas_eliminadas (List[str]): Producciones descartadas en la etapa.
        traza_iteraciones (List[str]): Registro paso a paso de conjuntos Vi o Wi.
    """

    gramatica_resultante: GramaticaFormal
    simbolos_eliminados: List[str]
    reglas_eliminadas: List[str]
    traza_iteraciones: List[str]

    def formatear_reporte(self, titulo: str, nombre_g: str) -> str:
        """Construye el informe textual detallado de la fase para la interfaz."""
        lineas = [f"=== {titulo} ===", "", "Iteraciones del algoritmo:"]
        lineas.extend(f"  {paso}" for paso in self.traza_iteraciones)
        lineas.append("")

        elim_s = (
            ", ".join(self.simbolos_eliminados)
            if self.simbolos_eliminados
            else "Ninguno"
        )
        lineas.append(f"Símbolos eliminados: {{ {elim_s} }}")

        if self.reglas_eliminadas:
            lineas.append("Reglas eliminadas:")
            lineas.extend(f"  - {r}" for r in self.reglas_eliminadas)
        else:
            lineas.append("Reglas eliminadas: Ninguna")

        lineas.append("")
        lineas.append(self.gramatica_resultante.formatear_cuadrupla(nombre_g))
        return "\n".join(lineas)


class EliminadorSimbolosInutiles:
    """
    Provee los métodos algorítmicos de punto fijo para eliminar símbolos no
    generativos y símbolos no alcanzables en una Gramática Libre de Contexto.
    """

    @staticmethod
    def eliminar_no_generativos(gramatica: GramaticaFormal) -> ResultadoEliminacion:
        """
        Algoritmo 1 — Eliminación de símbolos no generativos (páginas 7 y 8):
          - V1   = { A ∈ ΣN | ∃ (A -> α) ∈ P con α ∈ ΣT* }
          - Vi+1 = Vi ∪ { A ∈ ΣN | ∃ (A -> α) ∈ P con α ∈ (ΣT ∪ Vi)* }
          - Se detiene al alcanzar punto fijo Vi+1 = Vi (Vg = Vi).
        Elimina todo no terminal fuera de Vg y toda producción que lo contenga.

        Args:
            gramatica (GramaticaFormal): Gramática de entrada G.

        Returns:
            ResultadoEliminacion: Gramática G1 sin símbolos no generativos y traza.
        """
        terminales_set = set(gramatica.terminales)
        generativos: Set[str] = set()
        traza: List[str] = []

        paso = 0
        while True:
            paso += 1
            nuevos: Set[str] = set(generativos)
            permitidos = terminales_set | generativos

            for lhs, rhs in gramatica.reglas:
                if all(sim in permitidos for sim in rhs):
                    nuevos.add(lhs)

            ordenados = [nt for nt in gramatica.noterminales if nt in nuevos]
            traza.append(f"V{paso} = {{ {', '.join(ordenados) if ordenados else '∅'} }}")

            if nuevos == generativos:
                traza.append(f"Punto fijo alcanzado: Vg = V{paso}")
                break
            generativos = nuevos

        nt_conservados = [nt for nt in gramatica.noterminales if nt in generativos]
        nt_eliminados = [nt for nt in gramatica.noterminales if nt not in generativos]

        reglas_ok: List[Tuple[str, List[str]]] = []
        reglas_elim: List[str] = []
        permitidos_final = terminales_set | generativos

        for lhs, rhs in gramatica.reglas:
            if lhs in generativos and all(sim in permitidos_final for sim in rhs):
                reglas_ok.append((lhs, rhs))
            else:
                reglas_elim.append(GramaticaFormal.formatear_regla(lhs, rhs))

        inicial_g1 = (
            gramatica.simbolo_inicial
            if gramatica.simbolo_inicial in generativos
            else ""
        )
        if not inicial_g1:
            traza.append("AVISO: El símbolo inicial S no es generativo -> L(G) = ∅.")

        g1 = GramaticaFormal(
            noterminales=nt_conservados,
            terminales=gramatica.terminales,
            simbolo_inicial=inicial_g1,
            reglas=reglas_ok,
        )
        return ResultadoEliminacion(g1, nt_eliminados, reglas_elim, traza)

    @staticmethod
    def eliminar_no_alcanzables(gramatica: GramaticaFormal) -> ResultadoEliminacion:
        """
        Algoritmo 2 — Eliminación de símbolos no alcanzables (páginas 14 y 15):
          Recibe G1 (salida del Algoritmo 1) y calcula los símbolos alcanzables:
          - W1   = { S }
          - Wi+1 = Wi ∪ { X ∈ (ΣN' ∪ ΣT) | ∃ (A -> αXβ) ∈ P1 con A ∈ Wi }
          - Se detiene al alcanzar punto fijo Wi+1 = Wi (Wa = Wi).
        Elimina los símbolos (no terminales y terminales) fuera de Wa y sus reglas.

        Args:
            gramatica (GramaticaFormal): Gramática G1 resultante del Paso 1.

        Returns:
            ResultadoEliminacion: Gramática final limpia G2 y traza de conjuntos Wi.
        """
        if not gramatica.simbolo_inicial:
            g_vacia = GramaticaFormal([], [], "", [])
            return ResultadoEliminacion(
                gramatica_resultante=g_vacia,
                simbolos_eliminados=gramatica.noterminales + gramatica.terminales,
                reglas_eliminadas=[
                    GramaticaFormal.formatear_regla(l, r) for l, r in gramatica.reglas
                ],
                traza_iteraciones=[
                    "S fue eliminado en el Paso 1; no existen símbolos alcanzables."
                ],
            )

        alcanzables: Set[str] = {gramatica.simbolo_inicial}
        traza: List[str] = [f"W1 = {{ {gramatica.simbolo_inicial} }}"]
        todos = gramatica.noterminales + gramatica.terminales

        paso = 1
        while True:
            paso += 1
            nuevos: Set[str] = set(alcanzables)

            for lhs, rhs in gramatica.reglas:
                if lhs in alcanzables:
                    nuevos.update(rhs)

            ordenados = [s for s in todos if s in nuevos]
            traza.append(f"W{paso} = {{ {', '.join(ordenados)} }}")

            if nuevos == alcanzables:
                traza.append(f"Punto fijo alcanzado: Wa = W{paso}")
                break
            alcanzables = nuevos

        nt_ok = [nt for nt in gramatica.noterminales if nt in alcanzables]
        t_ok = [t for t in gramatica.terminales if t in alcanzables]
        elim_sim = [s for s in todos if s not in alcanzables]

        reglas_ok: List[Tuple[str, List[str]]] = []
        reglas_elim: List[str] = []

        for lhs, rhs in gramatica.reglas:
            if lhs in alcanzables and all(sim in alcanzables for sim in rhs):
                reglas_ok.append((lhs, rhs))
            else:
                reglas_elim.append(GramaticaFormal.formatear_regla(lhs, rhs))

        g2 = GramaticaFormal(
            noterminales=nt_ok,
            terminales=t_ok,
            simbolo_inicial=gramatica.simbolo_inicial,
            reglas=reglas_ok,
        )
        return ResultadoEliminacion(g2, elim_sim, reglas_elim, traza)