@echo off
chcp 65001 >nul
setlocal
rem ============================================================
rem  Раскладывает файлы по папкам и объединяет txt для Клода.
rem  Положите этот файл в ту папку, где лежат документы и txt
rem  (например, Z:\Супервайзеры\Дамаскин), и запустите.
rem  Ничего не удаляет: старые txt переносятся в папку "_старые txt".
rem  Если названия папок у вас другие - поправьте строки ниже.
rem ============================================================
set "GI=2К акции"
set "PW=ProWash акции"
set "ZK=Гранд Импорт заказы"
set "TXT=Задания и ответы Клода.txt"

set "BASE=%~dp0"
cd /d "%BASE%"

for %%D in ("%GI%" "%PW%" "%ZK%") do if not exist "%%~D\" mkdir "%%~D"

echo --- Акции ProWash  -^> "%PW%"
for %%F in ("*ProWash*.xls*" "*Активност*.xls*") do if exist "%%~F" (move /-y "%%~F" "%PW%\" && echo   %%~F)

echo --- Акции Гранд Импорт  -^> "%GI%"
for %%F in ("*Локальн*.doc*" "*акци*.doc*" "*акці*.doc*") do if exist "%%~F" (move /-y "%%~F" "%GI%\" && echo   %%~F)

echo --- Обороты, бланки, прайсы  -^> "%ZK%"
for %%F in ("*оборот*.xls*" "*заказ*.xls*" "*бланк*.xls*" "*прайс*.xls*") do if exist "%%~F" (move /-y "%%~F" "%ZK%\" && echo   %%~F)

echo --- Объединяю txt в "%TXT%"
if not exist "_старые txt\" mkdir "_старые txt"
if not exist "%TXT%" type nul > "%TXT%"
for %%F in ("*задан*.txt" "*ответ*.txt" "Общение и вопросы.txt") do (
  if exist "%%~F" if /i not "%%~nxF"=="%TXT%" (
    >>"%TXT%" echo.
    >>"%TXT%" echo ==================================================
    >>"%TXT%" echo  %%~nF
    >>"%TXT%" echo ==================================================
    type "%%~F" >> "%TXT%"
    move /-y "%%~F" "_старые txt\" >nul
    echo   добавлен: %%~nxF
  )
)

echo.
echo Готово. Проверьте "%TXT%"; если всё на месте, папку "_старые txt" можно удалить.
explorer "%BASE%"
pause
