#include <cstdio>
#include <ppl.hh>

using namespace Parma_Polyhedra_Library;

int main() {
    // the triangle x >= 0, y >= 0, x + y <= 1
    Variable x(0), y(1);
    C_Polyhedron p(2);
    p.add_constraint(x >= 0);
    p.add_constraint(y >= 0);
    p.add_constraint(x + y <= 1);

    Coefficient num, den;
    bool is_max;
    if (!p.is_bounded() || p.is_empty() || !p.maximize(x + 2 * y, num, den, is_max) ||
        !is_max || num != 2 || den != 1) {
        std::fprintf(stderr, "ppl test failed\n");
        return 1;
    }

    // cutting it with x + y >= 2 leaves nothing
    p.add_constraint(x + y >= 2);
    if (!p.is_empty()) {
        std::fprintf(stderr, "ppl test failed: not empty\n");
        return 1;
    }
    std::printf("ppl test passed\n");
    return 0;
}
