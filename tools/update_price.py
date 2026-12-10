#!/usr/bin/env python3
"""Обновление прайса «Сканера цін».

Использование:
  python3 tools/update_price.py ПРАЙС.xlsx STAFF.json [--date "10 грудня 2026"] [--dry-run]

Что делает:
  1. Читает Excel из 1С (первый лист с данными), сам находит колонки:
     штрихкод, название, цена, цена со скидкой (если есть).
  2. Пропускает строки без штрихкода.
  3. Шифрует прайс (AES-GCM) и пишет в корень репозитория p-XXXX.bin и access.json
     (ключ прайса завёрнут отдельно под код каждого активного сотрудника из STAFF.json).
  STAFF.json — секретный, НЕ класть в репозиторий (репозиторий публичный).
Нужно: pip install openpyxl cryptography
"""
import sys, os, re, json, gzip, glob, base64, hashlib, secrets, argparse, datetime
import openpyxl
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONTHS = ['січня','лютого','березня','квітня','травня','червня','липня','серпня','вересня','жовтня','листопада','грудня']

def num(v):
    if v is None or v == '': return None
    if isinstance(v, (int, float)): return round(float(v), 2)
    s = re.sub(r'[\s ]', '', str(v)).replace(',', '.')
    try: return round(float(s), 2)
    except ValueError: return None

def is_bc(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool): v = str(int(v))
    return bool(re.fullmatch(r'\d{3,15}', str(v or '').strip().rstrip('.')))

def read_rows(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    best = []
    for ws in wb.worksheets:
        rows = [list(r) for r in ws.iter_rows(values_only=True) if any(v not in (None, '') for v in r)]
        if len(rows) > len(best): best = rows
    return best

def detect(rows):
    nc = max(len(r) for r in rows)
    head, g = -1, {}
    for i, r in enumerate(rows[:10]):
        t = [str(v or '').lower() for v in r]
        if any(re.search(r'штрих|barcode|наимен|номенкл|назва|цена|ціна', s) for s in t):
            head = i
            for j, s in enumerate(t):
                if re.search(r'штрих|barcode|ean', s): g.setdefault('b', j)
                elif re.search(r'наимен|номенкл|товар|назв', s): g.setdefault('n', j)
                elif re.search(r'цена|ціна|price|розн', s):
                    if 'p' not in g: g['p'] = j
                    else: g.setdefault('p2', j)
            break
    data = rows[head + 1:]
    st = []
    for c in range(nc):
        b = t = n = 0
        for r in data:
            v = r[c] if c < len(r) else None
            if v in (None, ''): continue
            if is_bc(v) and (isinstance(v, int) or len(str(v)) >= 8): b += 1
            elif num(v) is not None: n += 1
            elif re.search(r'[a-zа-яіїєґ]{2}', str(v), re.I): t += 1
        st.append((b, t, n))
    used = set(g.values())
    if 'b' not in g: g['b'] = max((c for c in range(nc) if c not in used), key=lambda c: st[c][0]); used.add(g['b'])
    if 'n' not in g: g['n'] = max((c for c in range(nc) if c not in used), key=lambda c: st[c][1]); used.add(g['n'])
    pr = [c for c in range(nc) if c not in used and st[c][2] > len(data) * 0.2]
    if 'p' not in g and pr: g['p'] = pr.pop(0)
    if 'p2' not in g:
        rest = [c for c in range(nc) if c not in set(g.values()) and c > g.get('p', -1) and st[c][2] > 0]
        if rest: g['p2'] = rest[0]
    return data, g

def build_items(data, g):
    items, skipped = [], 0
    for r in data:
        get = lambda k: r[g[k]] if k in g and g[k] < len(r) else None
        bc = get('b')
        if isinstance(bc, float): bc = int(bc)
        bc = '' if bc is None else str(bc).strip().rstrip('.')
        if not bc: skipped += 1; continue
        name = re.sub(r'\s+', ' ', str(get('n') or '')).strip()
        if name.startswith('#'): name = ''
        p1, p2 = num(get('p')), num(get('p2'))
        items.append([bc, name or 'Без назви', '' if p1 is None else p1, '' if p2 is None else p2, ''])
    return items, skipped

def encrypt(items, staff, date):
    b64 = lambda b: base64.b64encode(b).decode()
    K = AESGCM.generate_key(256)
    for f in glob.glob(os.path.join(ROOT, 'p-*.bin')): os.remove(f)
    fname = 'p-' + secrets.token_hex(6) + '.bin'
    iv = secrets.token_bytes(12)
    blob = gzip.compress(json.dumps({'date': date, 'items': items}, ensure_ascii=False, separators=(',', ':')).encode())
    open(os.path.join(ROOT, fname), 'wb').write(iv + AESGCM(K).encrypt(iv, blob, None))
    keys = []
    for s in staff:
        if not s.get('active', True): continue
        salt = secrets.token_bytes(16)
        kk = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=100000).derive(s['code'].encode())
        iv2 = secrets.token_bytes(12)
        keys.append({'i': s['id'], 'h': hashlib.sha256((s['id'] + ':' + s['code']).encode()).hexdigest()[:4],
                     's': b64(salt), 'w': b64(iv2 + AESGCM(kk).encrypt(iv2, K, None))})
    secrets.SystemRandom().shuffle(keys)
    json.dump({'f': fname, 'k': keys}, open(os.path.join(ROOT, 'access.json'), 'w'))
    return fname, len(keys)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('xlsx'); ap.add_argument('staff')
    ap.add_argument('--date'); ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    d = datetime.date.today()
    date = a.date or f'{d.day} {MONTHS[d.month-1]} {d.year}'
    data, g = detect(read_rows(a.xlsx))
    letters = {k: openpyxl.utils.get_column_letter(v + 1) for k, v in g.items()}
    items, skipped = build_items(data, g)
    print('Колонки:', letters, '| товаров:', len(items), '| без штрихкода пропущено:', skipped)
    print('Первые строки:'); [print('  ', it) for it in items[:3]]
    if len(items) < 50 or 'p' not in g:
        sys.exit('ОШИБКА: подозрительно мало товаров или не найдена колонка цены — проверьте файл')
    if a.dry_run: sys.exit(0)
    staff = json.load(open(a.staff, encoding='utf-8'))
    f, n = encrypt(items, staff, date)
    print('Готово:', f, '| активных кодов:', n, '| дата:', date)
