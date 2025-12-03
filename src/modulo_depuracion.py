
"""
    -*- coding: utf-8 -*-

    Este módulo contiene las funciones necesarias para procesar, validar y depurar 
    un archivo de datos meteorológicos con observaciones y predicciones.

    FUNCIONES:
    - parsear_fecha()
    - parsear_linea()   llama a la función parsear_fecha()
    - procesar_datos()  llama a la función parsear_linea()
"""

from typing import Dict, Tuple, Union
from datetime import datetime
import re
import os


def parsear_fecha(fecha: str, hora: str) -> str:
        
        separador = r'[.:\/-]'
        fecha_formateada = re.sub(separador, '-', fecha)
        hora_formateada = re.sub(separador, ':', hora)
        fecha_hora_formateada = fecha_formateada + ' ' + hora_formateada
        
        try:
            fecha_hora_objeto_datetime = datetime.strptime(fecha_hora_formateada, "%Y-%m-%d %H:%M")
            return fecha_hora_objeto_datetime.strftime("%Y-%m-%d %H:%M")
        
        except Exception:
            raise ValueError (f"Hay un error en la fecha o la hora - formato no correcto")
            
        
def parsear_linea (linea: list, marcador: bool) -> Tuple[str, Union[float, Tuple[float, int]]]:
        
    if marcador: # Observaciones

        if len(linea) != 4:
            raise ValueError (f"Observación no valida - deberia de tener 4 elementos")
            
        velocidad = float(linea[3]) # Variable independiente
        produccion = int(linea[2])  # Variable dependiente
            
        if velocidad < 0 or produccion < 0:
            raise ValueError (f"Observacion no valida - valores de velocidad o produccion negativos")
           
        FechaHora = parsear_fecha(linea[0], linea[1])
        valor = (velocidad, produccion)

    else: # Predicciones

        if len(linea) != 3:
            raise ValueError (f"Prediccíon no valida - deberia de tener 3 elementos")
            
        velocidad = float(linea[2])
            
        if velocidad < 0:
            raise ValueError (f"Prediccion no valida - velocidad de prediccion negativa.")
            
        FechaHora = parsear_fecha(linea[0], linea[1])
        valor = velocidad
            
    return FechaHora, valor  
     

def procesar_datos(nombreArchivo: str) -> Dict[str, Dict]:
    
    diccionario_observaciones = {} 
    diccionario_predicciones = {} 
    
    lista_observaciones_corruptas = []  
    lista_predicciones_corruptas = [] 

    fechas_observaciones_duplicadas = set()
    fechas_predicciones_duplicadas = set()

    try:

        datos_muestra = open(nombreArchivo, 'r')

    except FileNotFoundError:

        print("Archivo de entrada no existente.\n")
        return {'observaciones': {}, 'predicciones': {}}


    datos_corruptos = open(os.path.join(os.path.dirname(nombreArchivo), 'Entradas_Corruptas'), 'w')

    with datos_muestra, datos_corruptos:

        marcador = None
            
        for linea in datos_muestra:

            linea = linea.strip() #Eliminamos espacios vacíos antes y después de cada linea
                
            if not linea:
                continue
                
            lista_linea= linea.split() #Cada linea se convierte en una lista de 'str' donde el elemento separador es el espacio en blanco.
                          
            if linea.lower().startswith('observaciones'):
                marcador = True
                    
            elif linea.lower().startswith('predicciones'):
                marcador = False
                    
            elif marcador:
                try:
                    FechaHora, (velocidad, produccion) = parsear_linea(lista_linea, marcador)
                        
                    if FechaHora in fechas_observaciones_duplicadas:
                        lista_observaciones_corruptas.append(linea + '\t(fecha y hora repetidas)\n')
                    
                    elif FechaHora in diccionario_observaciones:
                        lista_observaciones_corruptas.append(f"{FechaHora} {diccionario_observaciones[FechaHora][1]} {diccionario_observaciones[FechaHora][0]} \t(fecha y hora repetidas)\n")
                        lista_observaciones_corruptas.append(linea + '\t(fecha y hora repetidas)\n')
                        del diccionario_observaciones[FechaHora]
                        fechas_observaciones_duplicadas.add(FechaHora)
                    
                    else:
                        diccionario_observaciones[FechaHora] = (velocidad,  produccion)                        
                   
                except Exception as e:            
                    lista_observaciones_corruptas.append(linea + f'\t({e}) \n')   
                     
            else:
                try:
                    FechaHora, velocidad = parsear_linea(lista_linea, marcador)
                    
                    if FechaHora in fechas_predicciones_duplicadas:
                        lista_predicciones_corruptas.append(linea + '\t(fecha y hora repetidas)\n')

                    elif FechaHora in diccionario_predicciones:
                        lista_predicciones_corruptas.append(f"{FechaHora} {diccionario_predicciones[FechaHora]} \t(fecha y hora repetidas)\n") 
                        lista_predicciones_corruptas.append(linea + '\t(fecha y hora repetidas)\n')
                        del diccionario_predicciones[FechaHora]
                        fechas_predicciones_duplicadas.add(FechaHora)

                    else:
                        diccionario_predicciones[FechaHora] = velocidad            

                except Exception as e:            
                    lista_predicciones_corruptas.append(linea + f'\t({e}) \n')
                            
        datos_corruptos.write('Observaciones corruptas\n' + ''.join(lista_observaciones_corruptas))
        datos_corruptos.write('\nPredicciones corruptas\n' + ''.join(lista_predicciones_corruptas))

    
    return {'observaciones': diccionario_observaciones, 'predicciones': diccionario_predicciones}






