
"""

    Dado el conjunto de las Observaciones, hallamos la correlación entre la velocidad (X) y la producción (Y) calculando
    el coeficiente de correlación R de Pearson; asímismo, creamos una sencilla función para interpretar dicho valor y conocer
    el tipo de correlación entre velocidad y producción.

"""
    
from typing import Dict

def r_pearson(observaciones: Dict) -> float:
    
    n = len(observaciones)

    if n < 2:
        raise ValueError("Se requieren al menos 2 observaciones para calcular el Coeficiente R de Pearson.")

    x = [tupla[0] for tupla in observaciones.values()]                      # Lista velocidades
    y = [tupla[1] for tupla in observaciones.values()]                      # Lista producciones
    
    x_barra = sum(x) / n 
    y_barra = sum(y) / n

    sum_sq_x = sum([(xi - x_barra) ** 2 for xi in x])
    sum_sq_y = sum([(yi - y_barra) ** 2 for yi in y])

    if sum_sq_x == 0 or sum_sq_y == 0:
        raise ValueError("No se puede calcular el Coeficiente R de Pearson ya que la velocidad o la producción son constantes (desviación típica 0)")
    
    Sxx = sum_sq_x ** 0.5                                                   # Desviación típica velocidad
    Syy = sum_sq_y ** 0.5                                                   # Desviación típica produccion
    
    Sxy = sum([(xi - x_barra) * (yi - y_barra) for xi, yi in zip(x, y)])    # Covarianza
    
    coef_r_pearson = Sxy / (Sxx * Syy)
    
    return coef_r_pearson


def interpretacion_correlacion(r: float) -> str:

    ar = abs(r)

    if ar < 0.2:
        grado = "muy débil"
    elif ar < 0.4:
        grado = "débil"
    elif ar < 0.6:
        grado = "moderada"
    elif ar < 0.8:
        grado = "fuerte"
    else:
        grado = "muy fuerte"

    if r > 0:
        signo = "positiva"
    elif r < 0:
        signo = "negativa"
    else:
        signo = "nula"

    return f" r = {r:.3f} --> Correlación {grado} {signo}"