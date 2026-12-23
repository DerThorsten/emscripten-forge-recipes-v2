def test_import_ppl():
    import ppl


def test_triangle():
    from ppl import C_Polyhedron, Constraint_System, Variable

    x = Variable(0)
    y = Variable(1)
    cs = Constraint_System()
    cs.insert(x >= 0)
    cs.insert(y >= 0)
    cs.insert(x + y <= 1)
    triangle = C_Polyhedron(cs)
    corners = {str(g) for g in triangle.minimized_generators()}
    assert corners == {"point(1/1, 0/1)", "point(0/1, 1/1)", "point(0/1, 0/1)"}
