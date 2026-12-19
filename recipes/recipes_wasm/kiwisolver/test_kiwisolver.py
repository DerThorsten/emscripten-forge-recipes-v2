def test_import():
    from kiwisolver import Solver


def test_solve():
    from kiwisolver import Solver, Variable

    x = Variable("x")
    y = Variable("y")
    s = Solver()
    s.addConstraint(x + y == 10)
    s.addConstraint(x - y == 2)
    s.updateVariables()
    assert x.value() == 6
    assert y.value() == 4
