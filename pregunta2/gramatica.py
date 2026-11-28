"""
Módulo: gramatica.py
Curso: Teoría de Autómatas, Lenguajes y Computación (CC321-A) - FC-UNI.

Descripción:
    Modela la cuádrupla formal G = (ΣT, ΣN, S, P) de una Gramática Libre de
    Contexto y gestiona su lectura y exportación en formato diccionario JSON.
"""

import json
from typing import Dict, List, Tuple


class GramaticaFormal:
    """
    Representa formalmente una GLC mediante la cuádrupla G = (ΣT, ΣN, S, P).

    Atributos:
        noterminales (List[str]): Alfabeto de símbolos no terminales (ΣN).
        terminales (List[str]): Alfabeto de símbolos terminales (ΣT).
        simbolo_inicial (str): Símbolo distinguido S ∈ ΣN ("" si L(G) = ∅).
        reglas (List[Tuple[str, List[str]]]): Producciones como pares
            (cabeza, lista_tokens_cuerpo). Una lista vacía [] representa ε.
    """

    def __init__(
        self,
        noterminales: List[str],
        terminales: List[str],
        simbolo_inicial: str,
        reglas: List[Tuple[str, List[str]]],
    ) -> None:
        """Inicializa los cuatro componentes preservando el orden sin duplicados."""
        self.noterminales: List[str] = list(dict.fromkeys(noterminales))
        self.terminales: List[str] = list(dict.fromkeys(terminales))
        self.simbolo_inicial: str = simbolo_inicial
        self.reglas: List[Tuple[str, List[str]]] = reglas

    @classmethod
    def desde_archivo(cls, ruta_archivo: str) -> "GramaticaFormal":
        """
        Lee un archivo .txt o .json con estructura de diccionario del enunciado.

        Args:
            ruta_archivo (str): Ruta al fichero de entrada.

        Returns:
            GramaticaFormal: Instancia validada de la gramática.
        """
        with open(ruta_archivo, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
        return cls.desde_diccionario(datos)

    @classmethod
    def desde_diccionario(cls, datos: Dict) -> "GramaticaFormal":
        """
        Construye y valida la gramática a partir de un diccionario Python.

        Claves requeridas:
            'noterminales', 'terminales', 'simbolo_inicial', 'reglas'.

        Args:
            datos (Dict): Diccionario con la definición de la GLC.

        Raises:
            ValueError: Si faltan claves, S ∉ ΣN o hay símbolos no declarados.
        """
        claves_req = {"noterminales", "terminales", "simbolo_inicial", "reglas"}
        faltantes = claves_req - set(datos.keys())
        if faltantes:
            raise ValueError(f"Faltan claves obligatorias en el archivo: {faltantes}")

        noterminales = [str(x).strip() for x in datos["noterminales"]]
        terminales = [str(x).strip() for x in datos["terminales"]]
        inicial = str(datos["simbolo_inicial"]).strip()

        if inicial not in noterminales:
            raise ValueError(
                f"El símbolo inicial '{inicial}' debe pertenecer a 'noterminales'."
            )

        # Ordenar símbolos por longitud descendente para tokenización voraz segura
        todos_simbolos = sorted(noterminales + terminales, key=len, reverse=True)
        reglas_parseadas: List[Tuple[str, List[str]]] = []

        for regla_raw in datos["reglas"]:
            texto = str(regla_raw).replace("::=", "->").replace(":=", "->").strip()
            if "->" not in texto:
                raise ValueError(f"Regla inválida (falta '->'): {regla_raw}")

            izq, der = texto.split("->", 1)
            lhs = izq.strip()
            if lhs not in noterminales:
                raise ValueError(
                    f"La cabeza '{lhs}' en '{regla_raw}' no pertenece a 'noterminales'."
                )

            for alt in der.split("|"):
                tokens = cls._tokenizar_cuerpo(alt.strip(), todos_simbolos)
                par = (lhs, tokens)
                if par not in reglas_parseadas:
                    reglas_parseadas.append(par)

        return cls(noterminales, terminales, inicial, reglas_parseadas)

    @staticmethod
    def _tokenizar_cuerpo(cuerpo: str, simbolos_ordenados: List[str]) -> List[str]:
        """
        Segmenta el lado derecho de una regla en tokens válidos de ΣN ∪ ΣT.

        Args:
            cuerpo (str): Parte derecha de la producción (ej. 'aB', 'BD', 'ε').
            simbolos_ordenados (List[str]): Símbolos ordenados de mayor a menor longitud.

        Returns:
            List[str]: Secuencia de símbolos ([] representa la cadena vacía ε).
        """
        cuerpo = cuerpo.replace(" ", "")
        if cuerpo in ("", "ε", "epsilon", "lambda", "λ"):
            return []

        tokens: List[str] = []
        i = 0
        while i < len(cuerpo):
            emparejado = False
            for sim in simbolos_ordenados:
                if cuerpo.startswith(sim, i):
                    tokens.append(sim)
                    i += len(sim)
                    emparejado = True
                    break
            if not emparejado:
                raise ValueError(
                    f"Símbolo no declarado '{cuerpo[i]}' en el cuerpo '{cuerpo}'."
                )
        return tokens

    @staticmethod
    def formatear_regla(lhs: str, rhs: List[str]) -> str:
        """Devuelve la representación legible de una producción (ej. 'A -> aB')."""
        return f"{lhs} -> {''.join(rhs) if rhs else 'ε'}"

    def a_diccionario(self) -> Dict:
        """Exporta la gramática al mismo formato de diccionario JSON de entrada."""
        return {
            "noterminales": self.noterminales,
            "terminales": self.terminales,
            "simbolo_inicial": self.simbolo_inicial,
            "reglas": [
                f"{lhs}->{''.join(rhs) if rhs else 'ε'}" for lhs, rhs in self.reglas
            ],
        }

    def formatear_cuadrupla(self, nombre: str = "G") -> str:
        """
        Genera la salida formateada de la cuádrupla G = (ΣT, ΣN, S, P) siguiendo
        el orden formal establecido en el curso.

        Args:
            nombre (str): Etiqueta de la gramática (G, G1 o G2).

        Returns:
            str: Texto multilínea listo para mostrar en la interfaz gráfica.
        """
        t_str = ", ".join(self.terminales) if self.terminales else "∅"
        nt_str = ", ".join(self.noterminales) if self.noterminales else "∅"
        s_str = self.simbolo_inicial if self.simbolo_inicial else "∅"

        lineas = [
            f"Cuádrupla {nombre} = (ΣT, ΣN, S, P):",
            f"  ΣT (Terminales)    = {{ {t_str} }}",
            f"  ΣN (No Terminales) = {{ {nt_str} }}",
            f"  S  (Inicial)       = {s_str}",
            f"  P  (Producciones - {len(self.reglas)} reglas):",
        ]
        if not self.reglas:
            lineas.append("    ∅ (Sin producciones)")
        else:
            for idx, (lhs, rhs) in enumerate(self.reglas, start=1):
                lineas.append(f"    R{idx}: {self.formatear_regla(lhs, rhs)}")
        return "\n".join(lineas)