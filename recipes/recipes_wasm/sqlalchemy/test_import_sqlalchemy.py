import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# sqlalchemy is not imported at the top of this file: the first test has to
# be the first import, and it runs in a Python thread (threads flavor)


def work(n):
    """A database in memory of its own: core and ORM, returns plain data."""
    import sqlalchemy as sa
    from sqlalchemy.orm import Session, declarative_base, relationship

    Base = declarative_base()

    class User(Base):
        __tablename__ = "user"
        id = sa.Column(sa.Integer, primary_key=True)
        name = sa.Column(sa.String, nullable=False, unique=True)
        orders = relationship("Order", back_populates="user")

    class Order(Base):
        __tablename__ = "order"
        id = sa.Column(sa.Integer, primary_key=True)
        user_id = sa.Column(sa.ForeignKey("user.id"), nullable=False)
        amount = sa.Column(sa.Integer, nullable=False)
        user = relationship("User", back_populates="orders")

    engine = sa.create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        for i in range(n):
            user = User(name=f"user{i}")
            user.orders = [Order(amount=i * 10 + k) for k in range(i % 4)]
            session.add(user)
        session.commit()

        # ORM: objects and a lazy loaded relationship
        last = session.scalars(sa.select(User).order_by(User.id.desc())).first()
        orm = (last.name, sorted(order.amount for order in last.orders))

        # core: join, group, having, bound parameter
        query = (
            sa.select(User.name, sa.func.count(Order.id), sa.func.sum(Order.amount))
            .join(Order)
            .group_by(User.id)
            .having(sa.func.sum(Order.amount) > sa.bindparam("least"))
            .order_by(User.id)
        )
        rows = [tuple(row) for row in session.execute(query, {"least": n * 10})]

        # a constraint is checked
        session.add(User(name="user0"))
        with pytest.raises(sa.exc.IntegrityError):
            session.commit()
        session.rollback()
        count = session.scalar(sa.select(sa.func.count()).select_from(User))
    engine.dispose()
    return orm, rows, count, str(query.compile(engine)).count("JOIN")


def known_results():
    import sqlalchemy as sa
    from sqlalchemy.util import has_compiled_ext

    # the compiled (Cython) extensions are in use, not the Python fallback
    assert has_compiled_ext()
    from sqlalchemy.engine import _row_cy, row

    # the fallback _row_cy.py has the same module name: look at the file
    assert row.BaseRow is _row_cy.BaseRow
    assert _row_cy.__file__.endswith(".so")

    assert work(8) == (
        ("user7", [70, 71, 72]),
        [("user3", 3, 93), ("user6", 2, 121), ("user7", 3, 213)],
        8,
        1,
    )
    assert sa.text("select 1").compile().string == "select 1"


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "sqlalchemy" not in sys.modules
    known_results()


def test_on_the_main_thread():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [20, 30, 40, 50]
    serial = [work(n) for n in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(work, sizes)) == serial


@pytest.mark.threads
def test_engine_of_another_thread():
    # one connection, made on this thread, used by another one
    import sqlalchemy as sa
    from sqlalchemy.pool import StaticPool

    engine = sa.create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    table = sa.Table("t", sa.MetaData(), sa.Column("x", sa.Integer))
    table.metadata.create_all(engine)
    with engine.begin() as connection:
        connection.execute(table.insert(), [{"x": x} for x in range(100)])

    def total():
        with engine.connect() as connection:
            return connection.scalar(sa.select(sa.func.sum(table.c.x)))

    with ThreadPoolExecutor(max_workers=1) as pool:
        assert pool.submit(total).result() == 4950
    assert total() == 4950
    engine.dispose()


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(8)
    assert thread_pool.free() == thread_pool.size
