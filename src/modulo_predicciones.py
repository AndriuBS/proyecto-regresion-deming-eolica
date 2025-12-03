
"""

    Funciones:

    resultados() -> Calcula las predicciones de producción mediante una regresión a partir de los coeficientes betas y
    una variable independiente, que para el caso que nos ocupa es la variable 'velocidad'.


    resultados_ordenados() -> Ordena las predicciones calculadas en la función resultados() por orden cronológico según
    la variable 'fecha_hora'.

"""

from typing import Dict, Tuple, List
from datetime import datetime

def resultados(predicciones: Dict, betas: Tuple[float, float]) -> Dict:
    
    beta0, beta1 = betas
    diccionario_previsiones = {}
    
    for FechaHora, velocidad in predicciones.items():
        diccionario_previsiones[FechaHora] = round(beta0 + beta1*velocidad)
    
    return diccionario_previsiones

def resultados_ordenados(previsiones: Dict) -> List[Tuple[str, int]]:
    
    fecha_hora = previsiones.keys()
    fecha_hora_ordenadas = sorted(fecha_hora, key=lambda x: datetime.strptime(str(x), '%Y-%m-%d %H:%M'))
    
    ListaFinal = zip(fecha_hora_ordenadas, previsiones.values())
    
    for FechaHora, prevision in ListaFinal:
        print(f'{FechaHora} {round(prevision, 2)}')

