@echo off
chcp 65001 >nul
rem Создаёт структуру папок 2К в папке Дамаскин.
rem Существующие файлы НЕ трогает, ничего не удаляет и не переносит.

set "BASE=Z:\Супервайзеры\Дамаскин"
set "ROOT=%BASE%\2К"

if not exist "%BASE%\" (
  echo Не найдена папка "%BASE%".
  echo Откройте этот файл в Блокноте и исправьте путь в строке set "BASE=...".
  pause
  exit /b 1
)

mkdir "%ROOT%" 2>nul
mkdir "%ROOT%\1. Гранд Импорт акции" 2>nul
mkdir "%ROOT%\2. ПроВаш акции" 2>nul
mkdir "%ROOT%\3. Заказы Гранд Импорт и ПроВаш" 2>nul
mkdir "%ROOT%\4. Отчёты" 2>nul

if exist "%~dp0Общение и вопросы.txt" (
  if not exist "%ROOT%\Общение и вопросы.txt" copy "%~dp0Общение и вопросы.txt" "%ROOT%\" >nul
)

echo Готово: %ROOT%
explorer "%ROOT%"
pause
