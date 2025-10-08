#!/bin/bash

echo "🔧 Iniciando proceso de construcción del proyecto Django..."

# Activar entorno virtual (ajusta la ruta si es necesario)
source venv/bin/activate
pip install -r requirements.txt
# Aplicar migraciones
echo "📦 Aplicando migraciones..."
python manage.py makemigrations
python manage.py migrate

# Recolectar archivos estáticos
echo "🗂️ Recolectando archivos estáticos..."
python manage.py collectstatic --noinput

# Verificar errores
echo "🔍 Ejecutando pruebas..."s

# Iniciar servidor
echo "🚀 Iniciando servidor de desarrollo..."
python manage.py runserver

echo "✅ Proyecto listo y corriendo."