import sqlite3, _sqlite3
print("d:", _sqlite3.__file__)
con = sqlite3.connect(":memory:")
con.execute("create table t (a int, b text)")
con.executemany("insert into t values (?, ?)", [(1, "x"), (2, "y")])
con.create_function("twice", 1, lambda v: v * 2)
rows = con.execute("select twice(a), b from t order by a").fetchall()
print("d: sqlite", sqlite3.sqlite_version, rows)
assert rows == [(2, "x"), (4, "y")]
