#!/bin/bash
echo "======================================================="
echo "   AWI Pipeline - Lanzador Automatizado (Docker)"
echo "======================================================="
echo ""
echo "Este script construye la imagen de Docker, instala"
echo "todas las dependencias y ejecuta los 5 notebooks."
echo ""

# Auto-crear .env si no existe
if [ ! -f .env ]; then
    echo "[INFO] Archivo .env no detectado. Generando..."
    cat > .env << EOF
# Configuracion automatica de AWI
PYTHONUNBUFFERED=1
OUTPUT_PATH=./output_final
DATA_PATH=./data
EOF
    echo "[OK] Archivo .env generado."
else
    echo "[OK] Archivo .env detectado."
fi
echo ""

# Verificar Docker
if ! command -v docker &> /dev/null; then
    echo "[ERROR] Docker no esta instalado."
    echo "Instala Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "[ERROR] docker-compose no esta instalado."
    exit 1
fi

echo "[OK] Docker detectado. Iniciando entorno..."
echo ""

# Detectar si usar 'docker-compose' o 'docker compose'
if command -v docker-compose &> /dev/null; then
    DC="docker-compose"
else
    DC="docker compose"
fi

echo "[INFO] Deteniendo contenedores previos..."
$DC -f docker/docker-compose.yml down 2>/dev/null

echo "[INFO] Construyendo y ejecutando el pipeline..."
echo "Tiempo estimado: 4-8 minutos."
echo ""
$DC -f docker/docker-compose.yml up --build

echo ""
echo "======================================================="
echo "Proceso finalizado. Revisa la carpeta 'output_final/'"
echo "para ver graficos, datos, modelo y mapa interactivo."
echo "======================================================="
