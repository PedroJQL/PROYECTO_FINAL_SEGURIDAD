#!/bin/bash

echo "=== Proyecto Final B - Pruebas de Seguridad ==="

# Crear directorio para reportes
mkdir -p reports/dependency-check
mkdir -p reports/zap
mkdir -p test-reports

# Instalar dependencias
echo "Instalando dependencias..."
pip install -r requirements.txt

# Ejecutar pruebas unitarias
echo "Ejecutando pruebas unitarias..."
python -m pytest tests/ -v --junitxml=test-reports/junit.xml

# Ejecutar Dependency-Check si Docker está disponible
if command -v docker &> /dev/null; then
    echo "Ejecutando OWASP Dependency-Check..."
    docker run --rm -v $(pwd):/src owasp/dependency-check:8 \
        --project "ProyectoFinalB-Local" \
        --scan /src \
        --out /src/reports/dependency-check \
        --format HTML \
        --format JSON \
        --suppression /src/dependency-check-suppressions.xml
else
    echo "Docker no está disponible, omitiendo Dependency-Check"
fi

echo "Análisis completado. Reportes en la carpeta 'reports/'"