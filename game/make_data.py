"""Builds schema.sql: a small company database in the shape interview questions use."""
import random, datetime as dt
random.seed(2026)
depts = [(1,'Engineering'),(2,'Sales'),(3,'Marketing'),(4,'Support'),(5,'Research')]  # Research has no staff
emps = [  # id, name, salary, department_id, manager_id, hire_date
 (1,'Maya Chen',185000,1,None,'2016-03-01'),(2,'Omar Reyes',142000,1,1,'2018-07-15'),(3,'Lena Park',142000,1,1,'2019-02-11'),
 (4,'Tom Becker',118000,1,2,'2021-05-03'),(5,'Ana Silva',98000,1,2,'2023-01-09'),(6,'Raj Patel',125000,2,1,'2017-09-20'),
 (7,'Zoe Martin',131000,2,6,'2020-04-14'),(8,'Ben Okafor',76000,2,6,'2022-08-01'),(9,'Ivy Nguyen',76000,2,6,'2024-02-19'),
 (10,'Leo Rossi',68000,2,7,'2024-06-10'),(11,'Nora Kim',95000,3,1,'2019-11-04'),(12,'Sam Ortiz',72000,3,11,'2022-03-28'),
 (13,'Ella Wright',99000,3,11,'2021-10-12'),(14,'Kai Tanaka',58000,4,1,'2020-01-06'),(15,'Mia Lopez',61000,4,14,'2023-05-22'),
 (16,'Noah Fischer',54000,4,14,'2025-02-03')]
cities = ['Austin','Seattle','Boston','Denver',None]
first = ['Alex','Jordan','Taylor','Casey','Riley','Morgan','Jamie','Avery','Quinn','Drew','Skyler','Reese','Parker','Rowan','Emery','Hayden','Blake','Logan']
custs = []
for i, n in enumerate(first, 1):
    dom = random.choice(['gmail.com','gmail.com','yahoo.com','outlook.com','company.io'])
    email = f'{n.lower()}{random.randint(1,99)}@{dom}'
    custs.append([i, n, email, random.choice(cities), f'2024-{random.randint(1,12):02d}-{random.randint(1,28):02d}'])
custs[16][2] = custs[2][2]   # duplicate emails for the classic question
custs[17][2] = custs[5][2]
prods = [(1,'Trail Mix','Snacks',4.5),(2,'Protein Bar','Snacks',2.99),(3,'Dark Chocolate','Snacks',6.25),(4,'SQL Pocket Guide','Books',18.0),
 (5,'Python Crash Course','Books',35.0),(6,'Noise-Cancel Headphones','Electronics',199.0),(7,'USB-C Hub','Electronics',49.0),
 (8,'Mechanical Keyboard','Electronics',129.0),(9,'Desk Lamp','Home',39.0),(10,'Coffee Grinder','Home',89.0)]
orders, items = [], []
oid = 1
buyers = [c[0] for c in custs if c[0] not in (4, 9, 13)]   # 3 customers never order
for c in buyers:
    for _ in range(random.randint(1, 4)):
        d = dt.date(2025,1,1) + dt.timedelta(days=random.randint(0, 330))
        lines = random.sample(prods, random.randint(1,3)); amt = 0
        for p in lines:
            q = random.randint(1,3); items.append((oid, p[0], q)); amt += q*p[3]
        status = random.choices(['completed','completed','completed','cancelled','refunded'])[0]
        orders.append((oid, c, d.isoformat(), round(amt,2), status)); oid += 1
logins = set()
for u in range(1, 13):
    start = dt.date(2025,3,1) + dt.timedelta(days=random.randint(0,6))
    logins.add((u, start.isoformat()))
    if u in (1,2,4,7,9): logins.add((u, (start+dt.timedelta(days=1)).isoformat()))       # day-1 retention
    if u in (1,7): [logins.add((u,(start+dt.timedelta(days=k)).isoformat())) for k in (2,3)]  # 4-day streaks
    for _ in range(random.randint(0,3)): logins.add((u,(start+dt.timedelta(days=random.randint(5,20))).isoformat()))
weather, t = [], 12
for i in range(14):
    t += random.choice([-3,-2,-1,1,2,3,4]); weather.append((i+1,(dt.date(2025,4,1)+dt.timedelta(days=i)).isoformat(),t))
weather.pop(9)   # a missing day: comparing ids instead of dates gives a wrong answer
def v(x): return 'NULL' if x is None else (("'"+x.replace("'","''")+"'") if isinstance(x,str) else str(x))
ddl = ["CREATE TABLE departments(id INTEGER PRIMARY KEY, name TEXT);",
 "CREATE TABLE employees(id INTEGER PRIMARY KEY, name TEXT, salary INTEGER, department_id INTEGER, manager_id INTEGER, hire_date TEXT);",
 "CREATE TABLE customers(id INTEGER PRIMARY KEY, name TEXT, email TEXT, city TEXT, signup_date TEXT);",
 "CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL);",
 "CREATE TABLE orders(id INTEGER PRIMARY KEY, customer_id INTEGER, order_date TEXT, amount REAL, status TEXT);",
 "CREATE TABLE order_items(order_id INTEGER, product_id INTEGER, quantity INTEGER);",
 "CREATE TABLE logins(user_id INTEGER, login_date TEXT);",
 "CREATE TABLE weather(id INTEGER PRIMARY KEY, record_date TEXT, temperature INTEGER);"]
for name, rows in [('departments',depts),('employees',emps),('customers',custs),('products',prods),('orders',orders),('order_items',items),('logins',sorted(logins)),('weather',weather)]:
    ddl.append(f"INSERT INTO {name} VALUES " + ",".join("(" + ",".join(v(x) for x in r) + ")" for r in rows) + ";")
open('schema.sql','w').write("\n".join(ddl))
print(len(custs), 'customers', len(orders), 'orders', len(items), 'items', len(logins), 'logins')
