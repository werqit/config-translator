#!/bin/sh
# Запуск транслятора на Linux/macOS.
# Конфигурация читается из стандартного ввода, XML пишется в стандартный вывод.
# Пример: ./run.sh < examples/web_server.conf
cd "$(dirname "$0")" || exit 1
exec python3 src/main.py "$@"
