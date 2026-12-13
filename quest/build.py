"""Builds Query Quest (index.html) from head.part + body.part, reusing the Data Dungeon question bank in ../game."""
import json, sqlite3, sys
sys.path.insert(0, '../game')
import judge
G = '../game/'
schema = open(G + 'schema.sql').read(); arena = json.load(open(G + 'questions.json')); learn = json.load(open(G + 'learn.json')); judge_src = open(G + 'judge.py').read()
# extra.json: questions only Query Quest uses. They are added after the shared bank, so X(0) is the first one in extra.json
extra = json.load(open('extra.json')); base_n = len(arena); arena = arena + extra
L = lambda *ix: ['L%d' % i for i in ix]
A = lambda *ix: ['A%d' % i for i in ix]
X = lambda *ix: ['A%d' % (base_n + i) for i in ix]
# region order left to right: pool = questions monsters ask, boss = the boss question (its phases follow automatically)
POOLS = [
    {'pool': L(0, 1, 2, 3, 5, 6), 'boss': 'L4'},
    {'pool': L(7, 8) + ['L8p0'] + A(0, 1, 2, 3), 'boss': 'A4'},
    {'pool': L(9, 10, 11) + ['L11p0'] + A(5, 6, 7, 8), 'boss': 'A9'},
    {'pool': L(16, 17, 18, 19, 20) + ['L20p0'] + A(26, 27, 28, 29, 30, 31), 'boss': 'A32'},
    {'pool': L(12, 13) + A(10, 11, 12) + X(0), 'boss': 'A13'},
    {'pool': L(14) + A(14, 15, 16) + X(1), 'boss': 'A17'},
    {'pool': A(18, 19, 20) + X(2, 3), 'boss': 'A21'},
    {'pool': L(15) + ['L15p0'] + A(22, 23, 24) + X(4), 'boss': 'A25'},
]
def get(key):
    base, _, ph = key[1:].partition('p')
    q = (learn if key[0] == 'L' else arena)[int(base)]
    return q if not ph else q['phases'][int(ph)]
db = sqlite3.connect(':memory:'); db.executescript(schema)
payload = {}
for (t,) in db.execute("select name from sqlite_master where type='table'"):
    c = db.execute(f'select * from {t}'); payload[t] = {'columns': [d[0] for d in c.description], 'values': c.fetchall()}
judge.load_tables(json.dumps(payload))
used = []
for r in POOLS:
    keys = r['pool'] + [r['boss']] + ['%sp%d' % (r['boss'], i) for i in range(len(get(r['boss']).get('phases', [])))]
    assert get(r['boss']).get('boss'), r['boss']
    for k in keys:
        q = get(k); used.append(k)
        rows = json.loads(judge.run(q['a']))['values'] if q.get('lang') == 'py' else db.execute(q['a']).fetchall()
        assert rows and q['q'] and q['h'] and q.get('tt'), k
assert len(used) == len(set(used)), 'a question is used twice'
# zh.json: Chinese translation of every question, hint and lesson, keyed like POOLS
zh = json.load(open('zh.json'))
for k in used:
    z = zh.get(k); assert z and z.get('q') and z.get('h'), f'zh.json is missing {k}'
    if k[0] == 'L' and 'p' not in k: assert z.get('t') and z.get('e'), f'zh.json lesson {k} needs t and e'
assert not set(zh) - set(used), f'zh.json has unknown keys {set(zh) - set(used)}'
every = ['L%d' % i for i in range(len(learn))] + ['A%d' % i for i in range(len(arena))]
missing = [k for k in every if k not in used]
assert not missing, missing
assert '</script' not in judge_src
j = lambda o: json.dumps(o, ensure_ascii=False).replace('<', '\\u003c')
html = (open('head.part').read() + open('body.part').read())
for k, v in {'/*SCHEMA*/': j(schema), '/*QS*/': j(arena), '/*LEARN*/': j(learn), '/*POOLS*/': j(POOLS), '/*ZH*/': j(zh), '/*JUDGE*/': judge_src}.items():
    assert html.count(k) == 1, k; html = html.replace(k, v)
open('index.html', 'w').write(html)
print('ok', len(used), 'questions in', len(POOLS), 'regions,', len(html), 'bytes')
