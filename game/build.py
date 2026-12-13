"""Builds index.html from head.part + body.part, after checking every reference answer."""
import json, sqlite3
import judge
schema = open('schema.sql').read(); qs = json.load(open('questions.json')); learn = json.load(open('learn.json')); judge_src = open('judge.py').read()
db = sqlite3.connect(':memory:'); db.executescript(schema)
payload = {}
for (t,) in db.execute("select name from sqlite_master where type='table'"):
    cur = db.execute(f'select * from {t}'); payload[t] = {'columns': [d[0] for d in cur.description], 'values': cur.fetchall()}
judge.load_tables(json.dumps(payload))
for i, q in enumerate(qs):
    assert q['w'] in range(7) and q['p'] and q['h'], i
    rows = json.loads(judge.run(q['a']))['values'] if q.get('lang') == 'py' else db.execute(q['a']).fetchall()
    assert rows, f'level {i+1} returns nothing'
    if q['o']:  # an ordered answer must have a unique sort key, or a correct query could come back in another valid order
        assert len({r[0] for r in rows}) == len(rows) or len({r[-1] for r in rows}) == len(rows), f'level {i+1} has ties'
for zi in range(7):
    assert [q for q in qs if q['w'] == zi][-1].get('boss'), f'zone {zi+1} must end with a boss'
for i, q in enumerate(learn):
    assert q['w'] in range(5) and q['t'] and q['e'] and q['x'] and q['h'], i
    run = (lambda c: json.loads(judge.run(c))['values']) if q.get('lang') == 'py' else (lambda c: db.execute(c).fetchall())
    assert run(q['x']), f'lesson {i+1} example returns nothing'
    rows = run(q['a']); assert rows, f'lesson {i+1} returns nothing'
    if q['o']:
        assert len({r[0] for r in rows}) == len(rows) or len({r[-1] for r in rows}) == len(rows), f'lesson {i+1} has ties'
for zi in range(5):
    assert [q for q in learn if q['w'] == zi][-1].get('boss'), f'learn zone {zi+1} must end with a boss'
def check_extras(items, name):
    for i, q in enumerate(items):
        assert q.get('tt'), f'{name} {i+1} has no taunt'
        if q.get('phases'): assert q.get('boss'), f'{name} {i+1} has phases but is not a boss'
        for k, p in enumerate(q.get('phases', [])):
            assert p['q'] and p['h'] and p['tt'] and p.get('lang') == q.get('lang'), (name, i, k)
            rows = json.loads(judge.run(p['a']))['values'] if p.get('lang') == 'py' else db.execute(p['a']).fetchall()
            assert rows, f'{name} {i+1} phase {k+2} returns nothing'
            if p['o']: assert len({r[0] for r in rows}) == len(rows) or len({r[-1] for r in rows}) == len(rows), f'{name} {i+1} phase {k+2} has ties'
check_extras(qs, 'level'); check_extras(learn, 'lesson')
assert '</script' not in judge_src
j = lambda o: json.dumps(o, ensure_ascii=False).replace('<', '\\u003c')
html = (open('head.part').read() + open('body.part').read()).replace('/*SCHEMA*/', j(schema)).replace('/*QS*/', j(qs)).replace('/*LEARN*/', j(learn)).replace('/*JUDGE*/', judge_src)
open('index.html', 'w').write(html)
print('ok', len(learn), 'lessons +', len(qs), 'arena levels,', sum(len(q.get('phases', [])) for q in qs + learn), 'boss phases,', len(html), 'bytes')
