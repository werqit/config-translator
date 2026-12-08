@echo off
rem Запуск транслятора на Windows.
rem Конфигурация читается из стандартного ввода, XML пишется в стандартный вывод.
rem Пример: run.bat < examples\web_server.conf
chcp 65001 > nul
python "%~dp0src\main.py" %*
