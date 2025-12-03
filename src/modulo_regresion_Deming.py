
"""

    *** Regresión de Deming ***
    
    Cálculo de los coeficientes beta0 y beta1 de la regresión ortogonal de Deming para las variables velocidad y producción.
    
"""

from typing import Dict, Tuple

def betas_regresion_deming(observaciones: Dict[str, Tuple[float,int]]) -> Tuple[float, float]:
    
    n = len(observaciones)
    
    if n < 2:

       raise ValueError("Se requieren al menos 2 observaciones válidas para calcular los coeficientes de regresion.")
    
    else:

        x = [tupla[0] for tupla in observaciones.values()]  # Lista de velocidades
        y = [tupla[1] for tupla in observaciones.values()]  # Lista de producciones

        x_barra = sum(x) / n    # Velocidad media
        y_barra = sum(y) / n    # Produccion media

        Sxx = sum([(xi - x_barra) ** 2 for xi in x]) / (n - 1)  # Varianza de la velocidad
        Syy = sum([(yi - y_barra) ** 2 for yi in y]) / (n - 1)  # Varianza de la produccion

        Sxy = sum([(xi - x_barra) * (yi - y_barra) for xi, yi in zip(x, y)]) / (n - 1)  # Covarianza

        beta1 = (Syy - Sxx + ((Syy - Sxx) ** 2 + 4 * Sxy ** 2) ** 0.5) / (2 * Sxy) 
        beta0 = y_barra - beta1 * x_barra
    
    return beta0, beta1