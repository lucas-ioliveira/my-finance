#!/bin/bash

set -e

echo "Aguardando o banco de dados..."
sleep 5

echo "Aplicando migrações..."
python manage.py migrate --noinput

echo "Coletando arquivos estáticos..."
python manage.py collectstatic --noinput

echo "Iniciando o processo principal..."

exec "$@"
