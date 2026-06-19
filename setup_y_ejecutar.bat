@echo off
setlocal
title AWI Pipeline - Lanzador Automatizado
echo =======================================================
echo    AWI Pipeline - Lanzador Automatizado (Docker)
echo =======================================================
echo.
echo Este script va a construir la imagen de Docker, 
echo instalar todas las dependencias y ejecutar todos los
echo notebooks del proyecto de manera secuencial y automatizada.
echo.

:: --- NUEVA LÓGICA: Auto-creación del archivo .env ---
if not exist .env (
    echo [INFO] Archivo .env no detectado. Generando configuracion por defecto...
    (
        echo # Configuracion automatica de AWI
        echo PYTHONUNBUFFERED=1
        echo OUTPUT_PATH=./output_final
        echo DATA_PATH=./data
    ) > .env
    echo [OK] Archivo .env generado con exito.
) else (
    echo [OK] Archivo .env detectado. Continuando...
)
echo.

:: Verificar si Docker está instalado
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker no esta instalado o no esta en el PATH.
    echo Por favor, instala Docker y vuelve a intentarlo.
    pause
    exit /b
)

echo [OK] Docker detectado. Iniciando entorno...
echo.

:: Limpiar ejecuciones previas y levantar contenedor
:: Usamos docker-compose para gestionar todo el ciclo de vida
echo [INFO] Deteniendo contenedores previos si existen...
docker-compose -f docker\docker-compose.yml down >nul 2>&1

echo [INFO] Construyendo y ejecutando el pipeline...
echo Esto puede tardar entre 2 y 4 minutos.
echo.
docker-compose -f docker\docker-compose.yml up --build

echo.
echo =======================================================
echo Proceso finalizado. Revisa la carpeta "output_final"
echo para visualizar el dashboard final y los mapas.
echo =======================================================
pause
endlocal