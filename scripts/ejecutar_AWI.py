import os
import sys
import subprocess
import time
import shutil
import glob


def ejecutar_notebook(notebook_path):
    print(f"\n[{time.strftime('%H:%M:%S')}] Iniciando ejecución de: {notebook_path}")

    nombre_base = os.path.basename(notebook_path)
    dir_salida = "output_final/notebooks_ejecutados"
    os.makedirs(dir_salida, exist_ok=True)

    notebook_dir = os.path.dirname(notebook_path)
    if not notebook_dir:
        notebook_dir = "."

    comando = [
        "jupyter", "nbconvert",
        "--to", "notebook",
        "--execute",
        "--ExecutePreprocessor.timeout=1200",
        "--output-dir", os.path.abspath(dir_salida),
        nombre_base
    ]

    try:
        resultado = subprocess.run(
            comando,
            cwd=notebook_dir,
            check=True, capture_output=True, text=True
        )
        print(f"[{time.strftime('%H:%M:%S')}] [OK] Exito al ejecutar {notebook_path}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[{time.strftime('%H:%M:%S')}] [ERROR] Fallo al ejecutar {notebook_path}")
        print("Salida de error stdout:")
        print(e.stdout[-1000:])
        print("Salida de error stderr:")
        print(e.stderr[-1000:])
        return False


def generar_carpetas():
    carpetas = [
        "data",
        "output_final",
        "output_final/graficos/fase1_eda",
        "output_final/graficos/fase2_datos_externos",
        "output_final/graficos/fase3_modelo",
        "output_final/graficos/fase4_ahorro",
        "output_final/graficos/fase5_dashboard",
        "output_final/datos",
        "output_final/modelo",
        "output_final/mapa",
        "output_final/notebooks_ejecutados",
    ]
    for carpeta in carpetas:
        os.makedirs(carpeta, exist_ok=True)
    print("[OK] Estructura output_final/ creada.")


def principal():
    print("="*50)
    print("INICIANDO PIPELINE DE EJECUCIÓN AWI")
    print("="*50)

    generar_carpetas()

    notebooks = [
        "Fase1_EDA/01_EDA_limpieza.ipynb",
        "Fase2_Datos_Externos/02_datos_externos.ipynb",
        "Fase3_Modelo_Predictivo/03_modelo_predictivo.ipynb",
        "Fase4_Motor_Ahorro/04_motor_ahorro.ipynb",
        "Fase5_Dashboard/05_dashboard_resumen.ipynb",
    ]

    tiempo_inicio = time.time()

    for idx, notebook in enumerate(notebooks, 1):
        print(f"\n--- FASE {idx}/5 ---")
        if not os.path.exists(notebook):
            print(f"[WARN] Notebook no encontrado en la ruta: {notebook}")
            sys.exit(1)

        exito = ejecutar_notebook(notebook)

        if not exito:
            print(f"\n[ERROR] El pipeline se ha detenido en la Fase {idx}.")
            sys.exit(1)

    # Generar predicciones futuras y mapa
    print("\n--- GENERANDO PREDICCIONES 2025-2030 ---")
    try:
        subprocess.run(
            [sys.executable, "generar_predicciones_futuro.py"],
            cwd="Fase3_Modelo_Predictivo",
            check=True, capture_output=True, text=True
        )
        print("[OK] Predicciones 2025-2030 generadas")
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Predicciones futuras: {e.stderr[-500:]}")

    print("\n--- GENERANDO MAPA INTERACTIVO ---")
    try:
        subprocess.run(
            [sys.executable, "build_map.py"],
            cwd="mapa",
            check=True, capture_output=True, text=True
        )
        print("[OK] Mapa interactivo generado en output_final/mapa/")
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Mapa: {e.stderr[-500:]}")

    tiempo_total = time.time() - tiempo_inicio
    minutos = int(tiempo_total // 60)
    segundos = int(tiempo_total % 60)

    print("\n" + "="*50)
    print(f"[EXITO] PIPELINE COMPLETADO")
    print(f"Tiempo total: {minutos}m {segundos}s")
    print("="*50)
    print("\nContenido de output_final/:")
    for root, dirs, files in os.walk("output_final"):
        level = root.replace("output_final", "").count(os.sep)
        indent = "  " * level
        print(f"{indent}{os.path.basename(root)}/")
        subindent = "  " * (level + 1)
        for file in files:
            print(f"{subindent}{file}")


if __name__ == "__main__":
    principal()
