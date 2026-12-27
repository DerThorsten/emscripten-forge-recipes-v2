import sys
import threading

import pytest

# (duckdb is not imported here: the first test imports it in a thread)


def group_by(con):
    """An aggregation large enough for DuckDB's parallel operators."""
    con.execute("CREATE OR REPLACE TABLE t AS SELECT i, i % 97 AS g FROM range(2000000) r(i)")
    rows = con.execute("SELECT g, SUM(i), COUNT(*) FROM t GROUP BY g ORDER BY g LIMIT 2").fetchall()
    return rows == [(0, 20618443287, 20619), (1, 20618463906, 20619)]


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    assert "duckdb" not in sys.modules
    import duckdb

    assert group_by(duckdb.connect())
    # only this thread is taken
    assert thread_pool.free() == thread_pool.size - 1


def test_import():
    import duckdb

    assert duckdb is not None


def test_basic_query():
    import duckdb

    con = duckdb.connect()
    result = con.execute("SELECT 42 AS answer").fetchall()
    assert result == [(42,)]


def test_create_table():
    import duckdb

    con = duckdb.connect()
    con.execute("CREATE TABLE t (x INTEGER, y VARCHAR)")
    con.execute("INSERT INTO t VALUES (1, 'hello'), (2, 'world')")
    result = con.execute("SELECT * FROM t ORDER BY x").fetchall()
    assert result == [(1, "hello"), (2, "world")]


def test_aggregation():
    import duckdb

    con = duckdb.connect()
    con.execute("CREATE TABLE nums AS SELECT * FROM range(10) t(i)")
    result = con.execute("SELECT SUM(i), COUNT(*) FROM nums").fetchone()
    assert result == (45, 10)


def test_serial(request):
    # (also without threads) DuckDB is built without threads in either
    # flavor: one thread, the calling one, and more is an error. When that
    # changes this test has to say how many threads are kept.
    import duckdb

    con = duckdb.connect()
    assert con.execute("SELECT current_setting('threads')").fetchone() == (1,)
    assert group_by(con)
    with pytest.raises(duckdb.NotImplementedException, match="compiled without threads"):
        con.execute("SET threads TO 64")
    assert group_by(con)
    if sys._emscripten_info.pthreads:
        thread_pool = request.getfixturevalue("thread_pool")
        assert thread_pool.free() == thread_pool.size


@pytest.mark.threads
def test_python_threads(thread_pool):
    # every thread of the pool queries the same database, each with a cursor
    import duckdb

    con = duckdb.connect()
    assert group_by(con)
    counts = []
    all_started = threading.Barrier(thread_pool.size)

    def work():
        cursor = con.cursor()
        all_started.wait(120)
        counts.append(cursor.execute("SELECT COUNT(*), SUM(g) FROM t").fetchone())

    threads = [threading.Thread(target=work, daemon=True) for _ in range(thread_pool.size)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(120)
    assert not any(thread.is_alive() for thread in threads), "deadlock"
    assert counts == [(2000000, sum(i % 97 for i in range(2000000)))] * thread_pool.size
    assert thread_pool.free() == thread_pool.size
