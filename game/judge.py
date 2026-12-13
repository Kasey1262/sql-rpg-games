import json, io, contextlib
import pandas as pd

TABLES = {}

def load_tables(payload):
    for name, t in json.loads(payload).items():
        TABLES[name] = pd.DataFrame(t["values"], columns=t["columns"])

def _cell(v):
    if v is None:
        return None
    try:
        if pd.isna(v):
            return None
    except (TypeError, ValueError):
        pass
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, float):
        v = round(v, 2)
        if v == int(v):
            v = int(v)
    return v

def _frame(x):
    if isinstance(x, pd.Series):
        x = x.to_frame()
    if not isinstance(x, pd.DataFrame):
        return pd.DataFrame([[x]], columns=["value"])
    if isinstance(x.columns, pd.MultiIndex):
        x.columns = ["_".join(map(str, c)) for c in x.columns]
    named = isinstance(x.index, pd.MultiIndex) or x.index.name is not None
    return x.reset_index() if named else x.reset_index(drop=True)

def run(code):
    ns = {"pd": pd}
    ns.update({k: v.copy() for k, v in TABLES.items()})
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(code, ns)
    if "result" not in ns:
        raise NameError("Put your answer in a variable called result, e.g. result = df[...]")
    df = _frame(ns["result"])
    return json.dumps({"out": buf.getvalue()[-4000:], "columns": [str(c) for c in df.columns],
                       "values": [[_cell(v) for v in row] for row in df.itertuples(index=False, name=None)]}, default=str)
