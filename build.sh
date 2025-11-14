#!/usr/bin/env bash
# Build script для Render.com

set -o errexit

# Установка зависимостей
pip install --upgrade pip
pip install -r requirements.txt

# Инициализация базы данных
python init_db.py

