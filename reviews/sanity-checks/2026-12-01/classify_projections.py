import csv, re, sys, collections
base = sys.argv[1]
ex = list(csv.DictReader(open(f'{base}/processed_data/technology_database/example.csv', encoding='utf-8-sig')))
notes = collections.defaultdict(list)
for r in csv.DictReader(open(f'{base}/processed_data/technology_database/example-parameter.csv', encoding='utf-8-sig')):
    notes[r['example-id']].append(r['note'])
YEAR = re.compile(r"(?<![\d-])(20\d\d|19\d\d)(?![\d])")
HEAD_WORDS = [(re.compile(r"\bfuture\b(?! units)", re.I), 'future case'),
              (re.compile(r"\bprojection\b|\bprojected\b(?! start)", re.I), 'projection'),
              (re.compile(r"target KPI|\btarget estimate\b", re.I), 'target'),
              (re.compile(r"long-term estimate", re.I), 'long-term estimate'),
              (re.compile(r"cumulative capacity", re.I), 'after learning'),
              ]
NOTE_WORDS = [(re.compile(r"\bfuture cost", re.I), 'future cost'),
              (re.compile(r"\bprojected (capital|cost|to)\b|\bProjected capital", re.I), 'projection'),
              (re.compile(r"estimate for (20\d\d)", re.I), 'future year'),
              (re.compile(r"\b(20\d\d) (assumption|values|installation)\b", re.I), 'future year'),
              (re.compile(r"after learning|with \d+%/yr learning", re.I), 'after learning')]
NOT = re.compile(r"\(Current\)|Long Term project|first-of-a-kind \(Tables|projected start-up", re.I)
out = []
for e in ex:
    eid = e['example-id']; src = e['source-id']
    m = re.search(r"_(\d{4})_\d{3}$", src); pub = int(m.group(1)) if m else None
    head = ' '.join([eid.split(':', 1)[-1].replace('-', ' '), e.get('process', ''), e.get('detail', '')])
    if NOT.search(head):
        continue
    kind = basis = None
    if pub:
        txt = re.sub(r"\(LL \d{4}\)", "", ' '.join([e.get('process', ''), e.get('detail', '')]))  # Gas STAR edition dates
        ys = [int(y) for y in YEAR.findall(txt)]
        fut = [y for y in ys if y >= pub + 3]
        if fut:
            kind, basis = 'future year', f"names {max(fut)}, {max(fut) - pub} years after the source's {pub} publication"
    if not kind:
        for rx, k in HEAD_WORDS:
            if (mm := rx.search(head)):
                kind, basis = k, f"named '{mm.group(0)}'"; break
    if not kind:
        for n in notes.get(eid, []):
            if NOT.search(n):
                continue
            for rx, k in NOTE_WORDS:
                if (mm := rx.search(n)):
                    if k == 'future year' and pub and int(re.search(r"20\d\d", mm.group(0)).group(0)) < pub + 3:
                        continue
                    kind, basis = k, f"its extraction note says '{mm.group(0)}'"; break
            if kind:
                break
    if kind:
        out.append([eid, src, kind, basis, 'Brad 2026-12-01 (projections never outrank current costs); classified from the example name and extraction notes'])
w = csv.writer(sys.stdout, lineterminator='\n')
w.writerow(['example-id', 'source-id', 'kind', 'basis', 'decided'])
w.writerows(sorted(out))
