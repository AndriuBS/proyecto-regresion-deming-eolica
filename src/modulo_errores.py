

"""
    *** Cálculo del EMA (error medio absoluto) y del ECM (error cuadratico medio) trimestral
    
    Se crea la funci?n ema_ecm() en la que el input es un diccionario de observaciones y el output 
    es un diccionario con los EMA y los ECM de cada trimestre, con la siguiente estructura:

    {
        'EMA': {1:EMA_Trimestre1, 2:EMA_Trimestre2, 3:EMA_Trimestre3, 4:EMA_Trimestre4},
        'ECM': {1:ECM_Trimestre1, 2:ECM_Trimestre2, 3:ECM_Trimestre3, 4:ECM_Trimestre4}
    }

    Si hay menos de 2 observaciones en un trimestre o el sumatorio de producciones es igual a 0, devuelve None para ese trimestre.
 """


from typing import Dict, Tuple
from collections import defaultdict

def ema_ecm(observaciones: Dict[str, Tuple[float,int]], betas: Tuple[float, float]) -> Dict[str, Dict]:
  
    beta0, beta1 = betas

    # Diccionario auxiliar donde las claves son los trimestres {1,2,3,4} y los valores son listas de tuplas (produccion, prediccion_produccion)
    aux_dict = defaultdict(list)

    ema_dict = {}
    ecm_dict = {}
    
    for FechaHora, (velocidad, produccion) in observaciones.items():
        
        mes = int(FechaHora.split(' ')[0].split('-')[1])
        trimestre = (mes - 1) // 3 + 1  
        prediccion_produccion = beta0 + beta1*velocidad
        aux_dict[trimestre].append((produccion, prediccion_produccion))
        
    
    for trimestre, valor in aux_dict.items(): 

        if len(valor) < 2:      

            ema_dict[trimestre] = None
            ecm_dict[trimestre] = None
            continue

        denominador = sum(produccion for produccion, _ in valor)

        if denominador == 0:
            ema_dict[trimestre] = None
            ecm_dict[trimestre] = None
            continue

        else:
            ema_dict[trimestre] = 100 * sum(abs(produccion - prediccion_produccion) for produccion, prediccion_produccion in valor) / sum(produccion for produccion, _ in valor)
            ecm_dict[trimestre] = 100 * pow(len(valor) * sum((produccion - prediccion_produccion)**2 for produccion, prediccion_produccion in valor) , 0.5) / sum(produccion for produccion, _ in valor)                                               

    return {'EMA': ema_dict, 'ECM': ecm_dict}

