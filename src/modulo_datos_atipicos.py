

"""
    *** Detección de Outliers - Datos Atípicos ***

    Se crean 3 funciones para detectar outliers con 3 métodos distintos:
        - Método de las 3 Desviaciones Típicas (3σ-sigmas)
        - Método Interquartílico (IQR)
        - Método DBSCAN (Clústering)

    En las 3 funciones el input es un diccionario de 'observaciones' 
    y el output son 2 diccionarios: diccionario_sin_outliers y diccionario_outliers

    * Los métodos de las 3σ e IQR son métodos univariantes y 
    el método DBSACN es un método multivariante, en este caso bivariante.

    Por último se crea una función para que el usuario elija qué método utilizar para extraer los outliers.
"""

from typing import Dict, Tuple, List
import math


def detectar_outliers_3σ(observaciones: Dict[str, Tuple[float, int]]) -> Dict[str, Tuple[float, int]]:
    """
    Detecta datos atípicos mediante la regla clásica de las 3 desviaciones estándar
    (3·sigma) aplicada de forma univariada sobre velocidad y producción.

    Crea un fichero 'Observaciones atipicas' con las observaciones marcadas como
    outliers y devuelve un diccionario sin dichos outliers.
    """

    diccionario_sin_outliers: Dict[str, Tuple[float, int]] = {}
    diccionario_outliers: Dict[str, Tuple[float, int]] = {}

    n = len(observaciones)
    if n == 0:
        return diccionario_sin_outliers, diccionario_outliers

    lista_velocidades = [tupla[0] for tupla in observaciones.values()]      # Lista velocidades
    lista_producciones = [tupla[1] for tupla in observaciones.values()]     # Lista producciones

    x_barra = sum(lista_velocidades) / n
    y_barra = sum(lista_producciones) / n

    # Varianzas (versión poblacional) y desviaciones típicas
    var_x = sum((xi - x_barra) ** 2 for xi in lista_velocidades) / n        # Varianza velocidad
    var_y = sum((yi - y_barra) ** 2 for yi in lista_producciones) / n       # Varianza producción

    Sxx = var_x ** 0.5                                                      # Desviación típica velocidad
    Syy = var_y ** 0.5                                                      # Desviación típica producción

    lim_velocidad_inf = x_barra - 3 * Sxx
    lim_velocidad_sup = x_barra + 3 * Sxx
    lim_produccion_inf = y_barra - 3 * Syy
    lim_produccion_sup = y_barra + 3 * Syy

    for clave, (vel, prod) in observaciones.items():
        es_outlier_vel = vel < lim_velocidad_inf or vel > lim_velocidad_sup
        es_outlier_prod = prod < lim_produccion_inf or prod > lim_produccion_sup

        if es_outlier_vel or es_outlier_prod:
            diccionario_outliers[clave] = (vel, prod)
        else:
            diccionario_sin_outliers[clave] = (vel, prod)

    return diccionario_sin_outliers, diccionario_outliers


def detectar_outliers_IQR(
    observaciones: Dict[str, Tuple[float, int]],
    factor: float = 1.5
) -> Tuple[Dict[str, Tuple[float, int]], Dict[str, Tuple[float, int]]]:
    """
    Detecta outliers univariados en velocidad y producción usando el método IQR (Tukey).

    Parámetros
    ----------
    observaciones : dict
        Diccionario {FechaHora: (velocidad, produccion)}.
    factor : float, opcional
        Multiplicador del IQR. Por defecto 1.5 (regla típica de Tukey).

    Devuelve
    --------
    diccionario_sin_outliers : dict
        Diccionario con las observaciones consideradas normales.
    diccionario_outliers : dict
        Diccionario con las observaciones consideradas atípicas
        (velocidad o  producción están fuera de [Q1 - factor*IQR, Q3 + factor*IQR])
    """

    # Con muy pocos datos el IQR no es muy informativo; no filtramos nada
    if len(observaciones) < 4:
        return observaciones.copy(), {}

    velocidades = [tupla[0] for tupla in observaciones.values()]
    producciones = [tupla[1] for tupla in observaciones.values()]

    def _median(sorted_vals: List[float]) -> float:
        n = len(sorted_vals)
        mid = n // 2
        if n % 2 == 1:
            return sorted_vals[mid]
        else:
            return 0.5 * (sorted_vals[mid - 1] + sorted_vals[mid])

    def _quartiles(vals: List[float]) -> Tuple[float, float]:
        """
        Calcula Q1 y Q3 al estilo Tukey:
        - ordena la lista
        - Q1 = mediana de la mitad inferior (sin incluir la mediana si n es impar)
        - Q3 = mediana de la mitad superior (sin incluir la mediana si n es impar)
        """
        vals_sorted = sorted(vals)
        n = len(vals_sorted)
        mid = n // 2
        if n % 2 == 0:
            lower = vals_sorted[:mid]
            upper = vals_sorted[mid:]
        else:
            lower = vals_sorted[:mid]       # excluimos el elemento central
            upper = vals_sorted[mid + 1:]
        q1 = _median(lower)
        q3 = _median(upper)
        return q1, q3

    # Velocidad
    q1_v, q3_v = _quartiles(velocidades)
    iqr_v = q3_v - q1_v
    lim_inf_v = q1_v - factor * iqr_v
    lim_sup_v = q3_v + factor * iqr_v

    # Producción
    q1_p, q3_p = _quartiles(producciones)
    iqr_p = q3_p - q1_p
    lim_inf_p = q1_p - factor * iqr_p
    lim_sup_p = q3_p + factor * iqr_p

    diccionario_sin_outliers: Dict[str, Tuple[float, int]] = {}
    diccionario_outliers: Dict[str, Tuple[float, int]] = {}

    for clave, (vel, prod) in observaciones.items():
        es_outlier_vel = vel < lim_inf_v or vel > lim_sup_v
        es_outlier_prod = prod < lim_inf_p or prod > lim_sup_p

        if es_outlier_vel or es_outlier_prod:
            diccionario_outliers[clave] = (vel, prod)
        else:
            diccionario_sin_outliers[clave] = (vel, prod)

    return diccionario_sin_outliers, diccionario_outliers


def detectar_outliers_dbscan(
    observaciones: Dict[str, Tuple[float, int]],
    eps: float = 0.8,
    min_muestras: int = 5,
    estandarizar: bool = True,
) -> Tuple[Dict[str, Tuple[float, int]], Dict[str, Tuple[float, int]]]:
    """
    Detecta outliers multivariados (velocidad, producción) usando un DBSCAN básico.

    Parámetros
    ----------
    observaciones : dict
        Diccionario {FechaHora: (velocidad, produccion)}.
    eps : float, opcional
        Radio de vecindad en el espacio (posiblemente estandarizado).
        Valores típicos: entre 0.5 y 1.5 si se estandariza.
    min_muestras : int, opcional
        Número mínimo de puntos vecinos para que un punto sea considerado "núcleo".
    estandarizar : bool, opcional
        Si True, se aplica estandarización (z-score) a velocidad y producción
        antes de medir distancias.

    Devuelve
    --------
    diccionario_sin_outliers : dict
        Diccionario con las observaciones asignadas a algún cluster (no ruido).
    diccionario_outliers : dict
        Diccionario con las observaciones marcadas como ruido por DBSCAN (label = -1).
    """

    n = len(observaciones)
    if n == 0:
        return {}, {}
    if n < min_muestras:
        # Con tan pocos puntos DBSCAN marcaría casi todo como ruido; mejor no tocar nada
        return observaciones.copy(), {}

    claves: List[str] = list(observaciones.keys())
    velocidades = [observaciones[k][0] for k in claves]
    producciones = [observaciones[k][1] for k in claves]

    # Estandarización simple (z-score) para que velocidad y producción
    # tengan peso comparable en la distancia euclídea
    if estandarizar:
        def _zscore(valores: List[float]) -> List[float]:
            m = sum(valores) / len(valores)
            var = sum((v - m) ** 2 for v in valores) / len(valores)
            sd = math.sqrt(var) if var > 0 else 1.0  # evitamos división por 0
            return [(v - m) / sd for v in valores]

        vel_norm = _zscore(velocidades)
        prod_norm = _zscore(producciones)
        puntos = list(zip(vel_norm, prod_norm))
    else:
        puntos = list(zip(velocidades, producciones))

    # Constantes de estado para DBSCAN
    NO_VISITADO = 0
    RUIDO = -1
    etiquetas: List[int] = [NO_VISITADO] * n

    def distancia(i: int, j: int) -> float:
        x1, y1 = puntos[i]
        x2, y2 = puntos[j]
        return math.hypot(x1 - x2, y1 - y2)

    def region_query(indice: int) -> List[int]:
        vecinos = []
        for j in range(n):
            if distancia(indice, j) <= eps:
                vecinos.append(j)
        return vecinos

    def expandir_cluster(indice: int, vecinos: List[int], cluster_id: int) -> None:
        etiquetas[indice] = cluster_id
        i = 0
        while i < len(vecinos):
            j = vecinos[i]
            if etiquetas[j] == RUIDO:
                etiquetas[j] = cluster_id
            if etiquetas[j] == NO_VISITADO:
                etiquetas[j] = cluster_id
                vecinos_j = region_query(j)
                if len(vecinos_j) >= min_muestras:
                    vecinos.extend(vecinos_j)
            i += 1

    cluster_actual = 0
    for i in range(n):
        if etiquetas[i] != NO_VISITADO:
            continue
        vecinos_i = region_query(i)
        if len(vecinos_i) < min_muestras:
            etiquetas[i] = RUIDO
        else:
            cluster_actual += 1
            expandir_cluster(i, vecinos_i, cluster_actual)

    # Construimos diccionarios de salida
    diccionario_sin_outliers: Dict[str, Tuple[float, int]] = {}
    diccionario_outliers: Dict[str, Tuple[float, int]] = {}

    for idx, clave in enumerate(claves):
        if etiquetas[idx] == RUIDO:
            diccionario_outliers[clave] = observaciones[clave]
        else:
            diccionario_sin_outliers[clave] = observaciones[clave]

    return diccionario_sin_outliers, diccionario_outliers


def elegir_metodo_outliers() -> str:

    print("\nSeleccione el método de detección de datos atípicos:")
    print("  1) Regla de las 3 desviaciones estándar (3σ)")
    print("  2) Método IQR (Tukey, factor 1.5)")
    print("  3) Método DBSCAN (eps = 0.8, min_muestras = 5)")
    print("  0) Cancelar análisis de datos atípicos")

    while True:
        opcion = input("Opción (0-3): ").strip()
        if opcion == "1":
            return "3sigma"
        elif opcion == "2":
            return "iqr"
        elif opcion == "3":
            return "dbscan"
        elif opcion == "0":
            return ""
        else:
            print("Opción no válida. Introduce 0, 1, 2 o 3.")