#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include <stdexcept>
#include <vector>

TEST_CASE("vector") {
    std::vector<int> v(3, 7);
    CHECK(v.size() == 3);
    v.push_back(1);
    CHECK(v.size() == 4);
    CHECK(v.back() == 1);
}

TEST_CASE("exceptions") {
    CHECK_THROWS_AS(throw std::runtime_error("x"), std::runtime_error);
    CHECK_NOTHROW((void)1);
}

TEST_CASE("sections") {
    int x = 0;
    SUBCASE("one") { x = 1; CHECK(x == 1); }
    SUBCASE("two") { x = 2; CHECK(x == 2); }
}
