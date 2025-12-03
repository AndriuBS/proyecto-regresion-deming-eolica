
"""
Programa principal de un problema de procesamiento y análsis de datos de producción de energía eólica.

Este script realiza las siguientes tareas:

1. Lee y depura los datos de entrada desde el fichero 'datos.txt'
   (eliminando observaciones corruptas o con problemas de formato).

2. Calcula la regresión de Deming entre velocidad del viento y producción
   para obtener los parámetros beta0 (intercepto) y beta1 (pendiente).

3. Calcula los errores EMA (Error Medio Absoluto) y ECM (Error Cuadrático Medio)
   por trimestre a partir de las observaciones válidas y la recta ajustada.

4. Genera predicciones de producción para las velocidades incluidas en el
   diccionario de predicciones y las muestra ordenadas cronológicamente.

5. (Opcional) Calcula el coeficiente de correlación de Pearson para las
   observaciones originales y muestra una breve interpretación de su valor.

6. (Opcional) Detecta datos atípicos (outliers) mediante uno de los métodos
   disponibles (3 sigmas, IQR o DBSCAN), informa del número de outliers
   encontrados, permite visualizarlos por pantalla y recalcula el coeficiente
   de Pearson sin esos datos para comparar ambos resultados.

"""

from modulo_depuracion import procesar_datos
from modulo_regresion_Deming import betas_regresion_deming
from modulo_errores import ema_ecm
from modulo_predicciones import resultados, resultados_ordenados
from modulo_correlacion import r_pearson, interpretacion_correlacion
from modulo_datos_atipicos import detectar_outliers_3σ, detectar_outliers_IQR, detectar_outliers_dbscan,elegir_metodo_outliers


def preguntar(mensaje: str) -> bool:

    while True:
        resp = input(mensaje).strip().lower()
        if resp in ("s", "si", "sí"):
            return True
        if resp in ("n", "no"):
            return False
        print("Por favor, responde 'S' o 'N'.")


def main() -> None:

    datos = procesar_datos('datos.txt')
    
    diccionario_observaciones = datos['observaciones']
    diccionario_predicciones = datos['predicciones']

    if len(diccionario_observaciones) < 2:
        print("Se requieren al menos 2 observaciones validas para realizar la regresion de Deming y poder estimar las predicciones de produccion.\n")
        return

    betas = betas_regresion_deming(diccionario_observaciones) 
    beta0, beta1 = betas     # 'Desempaquetamos' la tupla que nos devuelve betasRegresion
    
    print(f'{round(beta1, 2)} {round(beta0, 2)}')

    errores = ema_ecm(diccionario_observaciones, betas)

    ema_diccionario = errores['EMA'] # Error Medio Absoluto de los 4 trimestres
    ecm_diccionario = errores['ECM'] # Error Cuadratico Medio de los 4 trimestres

    for trimestre in range(1,5):
        ema = ema_diccionario.get(trimestre)
        ecm = ecm_diccionario.get(trimestre)

        if ema is None or ecm is None:
            print(f'Trimestre{trimestre} None None')
        else:
            print(f'Trimestre{trimestre} {round(ema, 2)} {round(ecm, 2)}')

    
    predicciones = resultados(diccionario_predicciones, betas)
    predicciones_ordenadas = resultados_ordenados(predicciones)

    if preguntar("\n¿Desea ver el coeficiente de correlación de Pearson para los datos originales? (S/N): "):

        try:
            r_original = r_pearson(diccionario_observaciones)
            print(interpretacion_correlacion(r_original))
        
        except ValueError as e:
            print(f"No se ha podido calcular el coeficiente de Pearson: {e}")

    if not preguntar("\n¿Desea analizar la existencia de datos atípicos (outliers)? (S/N): "):
        return

    metodo = elegir_metodo_outliers()
    if not metodo:
        print("Análisis de datos atípicos cancelado.")
        return

    # Selección de método
    if metodo == "3sigma":
        descripcion_metodo = "la regla de las 3 desviaciones estándar"
        diccionario_mejorado = detectar_outliers_3σ(diccionario_observaciones)
        # Reconstruimos el diccionario de outliers como los que ya no están en el mejorado
        outliers = {
            clave: valor
            for clave, valor in diccionario_observaciones.items()
            if clave not in diccionario_mejorado
        }

    elif metodo == "iqr":
        descripcion_metodo = "el método IQR (factor 1.5·IQR)"
        diccionario_mejorado, outliers = detectar_outliers_IQR(diccionario_observaciones)

    elif metodo == "dbscan":
        descripcion_metodo = "el método DBSCAN (eps = 0.8, min_muestras = 5)"
        diccionario_mejorado, outliers = detectar_outliers_dbscan(
            diccionario_observaciones,
            eps=0.8,
            min_muestras=5,
            estandarizar=True,
        )

    else:
        # No debería llegar aquí, pero por si acaso.
        print("Método de datos atípicos no reconocido. Saliendo...")
        return

    # Comprobamos si realmente se han eliminado observaciones
    if len(diccionario_mejorado) == len(diccionario_observaciones):
        print(f"No se han detectado observaciones atípicas según {descripcion_metodo}.")
        return

    n_outliers = len(outliers)
    print(f"Se han detectado {n_outliers} observaciones atípicas según {descripcion_metodo}.")

    # Opcional: mostrar outliers
    if preguntar("\n¿Desea visualizar por pantalla las observaciones atípicas? (S/N): "):
        for fecha_hora in sorted(outliers.keys()):
            vel, prod = outliers[fecha_hora]
            print(f"{fecha_hora} {vel} {prod}")

        if metodo == "3sigma":
            # Solo en este caso sabemos que se ha escrito el archivo 'Observaciones atipicas'
            print("Las observaciones atípicas también se han guardado en el archivo 'Observaciones atipicas'.")

    # Comparar coeficiente de Pearson antes y después de eliminar outliers
    if preguntar("\n¿Desea recalcular el coeficiente de Pearson sin los datos atípicos y ver la comparativa? (S/N): "):
        try:
            r_original = r_pearson(diccionario_observaciones)
            r_filtrado = r_pearson(diccionario_mejorado)

            print(f"\nCorrelación con todos los datos: {interpretacion_correlacion(r_original)}")
            print(f"\nCorrelación sin observaciones atípicas ({descripcion_metodo}): {interpretacion_correlacion(r_filtrado)}")
        
        except ValueError as e:
            print(f"\nNo se ha podido calcular el coeficiente de Pearson en alguno de los conjuntos: {e}")

    
if __name__ == '__main__':
    main()

   
    