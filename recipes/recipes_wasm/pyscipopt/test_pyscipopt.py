def test_import():
    import pyscipopt
    import pyscipopt.scip  # noqa: F401


def test_solve_lp():
    from pyscipopt import Model

    model = Model()
    x = model.addVar("x")
    y = model.addVar("y")
    model.setObjective(x + y, sense="maximize")
    model.addCons(2 * x + y <= 10)
    model.addCons(x + 3 * y <= 15)
    model.optimize()

    assert model.getStatus() == "optimal"
    assert abs(model.getObjVal() - 7.0) < 1e-6


def solve_exactly(path, right_hand_side):
    from pyscipopt import ExactModel

    path.write_text(
        "Minimize\n obj: x + 3 y\n"
        f"Subject To\n c1: x + y >= {right_hand_side}\n"
        "Bounds\n 0 <= x <= 1\n 0 <= y <= 1\nEnd\n"
    )
    model = ExactModel()
    model.hideOutput()
    model.readProblem(str(path))
    model.optimize()
    return model.getStatus()


def test_exact(tmp_path):
    # in rational numbers, without tolerances (scip and soplex with Boost)
    assert solve_exactly(tmp_path / "a.lp", "2") == "optimal"
    assert solve_exactly(tmp_path / "b.lp", "2.0000000001") == "infeasible"
