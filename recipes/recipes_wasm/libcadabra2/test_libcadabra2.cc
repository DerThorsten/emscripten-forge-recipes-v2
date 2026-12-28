// Upstream's samples (c++lib/trivial.cc, simple.cc) with known results.
#include "cadabra2++.hh"

#include <cstdlib>
#include <iostream>
#include <sstream>

using namespace cadabra;
using namespace cadabra::cpplib;

static void check(const Kernel& k, const ExPtr& ex, const std::string& expected) {
    std::ostringstream out;
    out << pprint(k, ex, false);
    std::string result = out.str();
    std::cout << result << std::endl;
    // a term may be printed with a space in front
    result.erase(0, result.find_first_not_of(' '));
    if (result != expected) {
        std::cerr << "expected: " << expected << std::endl;
        std::exit(1);
    }
}

int main() {
    // A B - B A = 2 A B, if A and B anticommute
    {
        Kernel k(true);
        inject_property<AntiCommuting>(k, "{A,B}");
        auto ex = "A B - B A"_ex(k);
        sort_product sp(k, *ex);
        sp.apply_generic();
        collect_terms ct(k, *ex);
        ct.apply_generic();
        check(k, ex, "2A B");
    }
    // big rational numbers (gmp)
    {
        Kernel k(true);
        auto ex = "1/3 a + 123456789012345678901234567890 a"_ex(k);
        collect_terms ct(k, *ex);
        ct.apply_generic();
        check(k, ex, "370370367037037036703703703671/3 a");
    }
    // the field strength in terms of its potential
    {
        Kernel k(true);
        inject_property<Indices>(k, "{m,n,p,q}", "position=free");
        inject_property<PartialDerivative>(k, "\\partial{#}");
        auto ex = "F_{m n}"_ex(k);
        auto rule = "F_{m n} = \\partial_{m}{A_{n}} - \\partial_{n}{A_{m}}"_ex(k);
        substitute subs(k, *ex, *rule);
        subs.apply_generic();
        check(k, ex, "\\partial_{m}(A_{n})-\\partial_{n}(A_{m})");
    }
    std::cout << "libcadabra2 test passed" << std::endl;
}
