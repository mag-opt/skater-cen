# private_map.json (после build.py) → таблица для Елены «№ → артикул → штрихкод».
# Запуск: python3 numbers_xlsx.py private_map.json Номери_каталогу_Точка_чистоти.xlsx
# Таблицу в репозиторий НЕ класть — только Елене (папка Nextcloud «Магазины → Прайс для Инстаграм»).
import sys,json,openpyxl
from openpyxl.styles import Font
rows=json.load(open(sys.argv[1],encoding='utf-8'))
wb=openpyxl.Workbook();ws=wb.active;ws.title='Номери'
ws.append(['№ на сайті','Артикул','Штрихкод','Назва','Ціна','Ціна акції'])
for c in ws[1]: c.font=Font(bold=True)
for r in sorted(rows,key=lambda r:r[0]): ws.append(r)
for col,w in zip('ABCDEF',(11,12,16,70,9,11)): ws.column_dimensions[col].width=w
ws.freeze_panes='A2';wb.save(sys.argv[2]);print('ok',len(rows))
