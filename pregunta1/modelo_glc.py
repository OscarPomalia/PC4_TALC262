"""
Módulo: modelo_glc.py
Curso: Teoría de Autómatas, Lenguajes y Computación (CC321-A) - FC-UNI.

Descripción:
    Encapsula la representación de una Gramática Libre de Contexto (GLC)
    mediante la librería NLTK (nltk.CFG y nltk.Tree) e implementa la generación
    controlada de cadenas garantizando terminación ante reglas recursivas.
"""

import random
from typing import Dict, List, Optional, Tuple

from nltk import CFG, Nonterminal, Production, Tree


class GramaticaGLC:
    """
    Modelo encargado de cargar, normalizar, validar y derivar cadenas sobre
    una Gramática Libre de Contexto (GLC) utilizando NLTK.

    Atributos:
        cfg (Optional[CFG]): Gramática libre de contexto parseada por NLTK.
        texto_original (str): Texto fuente de las producciones cargadas.
        alturas_minimas (Dict[Nonterminal, int]): Altura mínima de derivación
            hacia símbolos terminales para cada no terminal (control de ciclos).
        ultima_cadena (Optional[str]): Última cadena terminal generada.
        ultimo_arbol (Optional[Tree]): Árbol de derivación correspondiente.
        ultimas_reglas (List[str]): Secuencia de producciones aplicadas en la
            última derivación realizada.
    """

    def __init__(self) -> None:
        """Inicializa el modelo vacío sin ninguna gramática cargada."""
        self.cfg: Optional[CFG] = None
        self.texto_original: str = ""
        self.alturas_minimas: Dict[Nonterminal, int] = {}
        self.ultima_cadena: Optional[str] = None
        self.ultimo_arbol: Optional[Tree] = None
        self.ultimas_reglas: List[str] = []

    def esta_cargada(self) -> bool:
        """Indica si existe una gramática válida cargada en memoria."""
        return self.cfg is not None

    def cargar_desde_archivo(self, ruta_archivo: str) -> None:
        """
        Lee las reglas de una GLC desde un archivo de texto plano.

        Args:
            ruta_archivo (str): Ruta al archivo .txt con las producciones.

        Raises:
            OSError: Si el archivo no puede abrirse o leerse.
            ValueError: Si la gramática contiene errores sintácticos o no genera cadenas.
        """
        with open(ruta_archivo, "r", encoding="utf-8") as archivo:
            contenido = archivo.read()
        self.cargar_desde_texto(contenido)

    def cargar_desde_texto(self, texto: str) -> None:
        """
        Normaliza y carga una gramática en memoria validando que su símbolo
        inicial sea capaz de derivar al menos una cadena terminal.

        Args:
            texto (str): Reglas en formato NLTK o notación clásica de pizarra.

        Raises:
            ValueError: Si el texto está vacío, mal formado o S es no generativo.
        """
        if not texto.strip():
            raise ValueError("El contenido de la gramática está vacío.")

        texto_nltk = self._normalizar_a_nltk(texto)
        cfg_temporal = CFG.fromstring(texto_nltk)

        alturas = self._calcular_alturas_minimas(cfg_temporal)
        if cfg_temporal.start() not in alturas:
            raise ValueError(
                f"El símbolo inicial '{cfg_temporal.start()}' no genera "
                "ninguna cadena terminal (es un símbolo no generativo)."
            )

        self.cfg = cfg_temporal
        self.texto_original = texto.strip()
        self.alturas_minimas = alturas
        self.ultima_cadena = None
        self.ultimo_arbol = None
        self.ultimas_reglas = []

    @staticmethod
    def _normalizar_a_nltk(texto: str) -> str:
        """
        Traduce reglas escritas en notación clásica (ej. 'S -> aSa | ε' o '::=')
        al formato estricto de nltk.CFG (terminales delimitados por comillas).

        Si las reglas ya utilizan comillas simples o dobles, conserva la sintaxis
        NLTK nativa y solo normaliza los operadores '::=' / ':=' y símbolos vacíos.

        Args:
            texto (str): Reglas ingresadas desde archivo o editor manual.

        Returns:
            str: Reglas formateadas para nltk.CFG.fromstring().
        """
        lineas: List[str] = []
        for linea in texto.splitlines():
            linea = linea.strip()
            if not linea or linea.startswith("#"):
                continue
            linea = linea.replace("::=", "->").replace(":=", "->")
            lineas.append(linea)

        if not lineas:
            raise ValueError("No se encontraron reglas válidas en la entrada.")

        # Modo NLTK nativo si existen delimitadores de terminales con comillas
        if any(("'" in linea or '"' in linea) for linea in lineas):
            salida: List[str] = []
            for linea in lineas:
                if "->" not in linea:
                    raise ValueError(f"Regla inválida (falta '->'): {linea}")
                izq, der = linea.split("->", 1)
                izq = izq.strip().replace("<", "").replace(">", "")
                for alt in der.split("|"):
                    alt_limpia = alt.strip()
                    if alt_limpia in ("", "ε", "epsilon", "lambda", "λ", "''", '""'):
                        salida.append(f"{izq} -> ")
                    else:
                        salida.append(f"{izq} -> {alt_limpia}")
            return "\n".join(salida)

        # Modo notación clásica sin comillas: detectar no terminales por lado izquierdo
        no_terminales = set()
        reglas: List[Tuple[str, str]] = []
        for linea in lineas:
            if "->" not in linea:
                raise ValueError(f"Regla inválida (falta '->'): {linea}")
            izq, der = linea.split("->", 1)
            izq_limpio = izq.strip().replace("<", "").replace(">", "")
            no_terminales.add(izq_limpio)
            reglas.append((izq_limpio, der.strip()))

        nt_ordenados = sorted(no_terminales, key=len, reverse=True)
        producciones_nltk: List[str] = []

        for izq, der in reglas:
            for alt in der.split("|"):
                alt = alt.strip()
                if alt in ("", "ε", "epsilon", "lambda", "λ"):
                    producciones_nltk.append(f"{izq} -> ")
                    continue

                tokens: List[str] = []
                if " " in alt:
                    for tok in alt.split():
                        tok_limpio = tok.replace("<", "").replace(">", "")
                        if tok_limpio in no_terminales:
                            tokens.append(tok_limpio)
                        else:
                            tokens.append(f"'{tok}'")
                else:
                    i = 0
                    while i < len(alt):
                        emparejado = False
                        for nt in nt_ordenados:
                            if alt.startswith(nt, i):
                                tokens.append(nt)
                                i += len(nt)
                                emparejado = True
                                break
                        if not emparejado:
                            tokens.append(f"'{alt[i]}'")
                            i += 1

                producciones_nltk.append(f"{izq} -> {' '.join(tokens)}")

        return "\n".join(producciones_nltk)

    @staticmethod
    def _calcular_alturas_minimas(cfg: CFG) -> Dict[Nonterminal, int]:
        """
        Algoritmo iterativo de punto fijo que calcula la altura mínima del
        árbol de derivación hacia terminales para cada no terminal.

        Esto garantiza que la generación aleatoria siempre cierre sin caer
        en recursión infinita sobre reglas recursivas por izquierda o derecha.

        Args:
            cfg (CFG): Gramática de NLTK cargada.

        Returns:
            Dict[Nonterminal, int]: Mapa {NoTerminal: altura_minima}.
        """
        alturas: Dict[Nonterminal, int] = {}
        cambio = True
        while cambio:
            cambio = False
            for prod in cfg.productions():
                nts = [s for s in prod.rhs() if isinstance(s, Nonterminal)]
                if all(nt in alturas for nt in nts):
                    h = 1 + max((alturas[nt] for nt in nts), default=0)
                    if prod.lhs() not in alturas or h < alturas[prod.lhs()]:
                        alturas[prod.lhs()] = h
                        cambio = True
        return alturas

    def _altura_produccion(self, prod: Production) -> int:
        """Retorna la altura mínima requerida para cerrar una producción dada."""
        nts = [s for s in prod.rhs() if isinstance(s, Nonterminal)]
        if not all(nt in self.alturas_minimas for nt in nts):
            return 10**9
        return 1 + max((self.alturas_minimas[nt] for nt in nts), default=0)

    def _derivar_recursivo(
        self,
        simbolo: Nonterminal,
        profundidad: int,
        max_profundidad: int,
        reglas_usadas: List[str],
    ) -> Tuple[str, Tree]:
        """
        Expande recursivamente un no terminal seleccionando producciones válidas
        y construyendo en paralelo el árbol de derivación nltk.Tree exacto.

        Args:
            simbolo (Nonterminal): No terminal actual a expandir.
            profundidad (int): Nivel actual en el árbol de derivación.
            max_profundidad (int): Límite antes de forzar reglas de cierre.
            reglas_usadas (List[str]): Acumulador de producciones aplicadas.

        Returns:
            Tuple[str, Tree]: Par (subcadena terminal generada, subárbol nltk.Tree).
        """
        assert self.cfg is not None
        validas = [
            p
            for p in self.cfg.productions(lhs=simbolo)
            if self._altura_produccion(p) < 10**9
        ]

        if profundidad >= max_profundidad:
            h_min = min(self._altura_produccion(p) for p in validas)
            candidatas = [p for p in validas if self._altura_produccion(p) == h_min]
        else:
            candidatas = validas

        elegida = random.choice(candidatas)
        cuerpo_str = (
            " ".join(str(x) for x in elegida.rhs()) if elegida.rhs() else "ε"
        )
        reglas_usadas.append(f"{elegida.lhs()} -> {cuerpo_str}")

        if len(elegida.rhs()) == 0:
            return "", Tree(str(simbolo), ["ε"])

        partes: List[str] = []
        hijos: List = []
        for elem in elegida.rhs():
            if isinstance(elem, Nonterminal):
                subcad, subarb = self._derivar_recursivo(
                    elem, profundidad + 1, max_profundidad, reglas_usadas
                )
                partes.append(subcad)
                hijos.append(subarb)
            else:
                partes.append(str(elem))
                hijos.append(str(elem))

        return "".join(partes), Tree(str(simbolo), hijos)

    def generar_cadena(self, max_profundidad: int = 5) -> Tuple[str, Tree]:
        """
        Genera una nueva cadena del lenguaje L(G) junto con su árbol de
        derivación, intentando producir una cadena distinta a la anterior.

        Args:
            max_profundidad (int): Profundidad máxima antes de forzar cierre.

        Returns:
            Tuple[str, Tree]: (cadena resultante, árbol de derivación nltk.Tree).

        Raises:
            RuntimeError: Si aún no se ha cargado ninguna gramática.
        """
        if not self.cfg:
            raise RuntimeError("Primero debe cargar una gramática.")

        cadena_final = ""
        arbol_final: Optional[Tree] = None
        reglas_finales: List[str] = []

        for _ in range(15):
            prof_objetivo = random.randint(2, max_profundidad)
            reglas_intento: List[str] = []
            cadena, arbol = self._derivar_recursivo(
                self.cfg.start(), 0, prof_objetivo, reglas_intento
            )
            mostrar = cadena if cadena != "" else "ε"
            cadena_final, arbol_final, reglas_finales = mostrar, arbol, reglas_intento
            if mostrar != self.ultima_cadena:
                break

        self.ultima_cadena = cadena_final
        self.ultimo_arbol = arbol_final
        self.ultimas_reglas = reglas_finales
        assert arbol_final is not None
        return cadena_final, arbol_final