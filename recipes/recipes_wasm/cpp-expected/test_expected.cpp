#include <tl/expected.hpp>
#include <cstdio>
#include <string>

tl::expected<int, std::string> parse(const std::string &s) {
    if (s.empty() || s[0] < '0' || s[0] > '9') {
        return tl::make_unexpected(std::string("not a number: ") + s);
    }
    return std::stoi(s);
}

int main() {
    auto ok = parse("21").map([](int x) { return x * 2; });
    if (!ok || *ok != 42) {
        std::printf("map failed\n");
        return 1;
    }
    auto bad = parse("x").map([](int x) { return x * 2; });
    if (bad || bad.error() != "not a number: x") {
        std::printf("error path failed\n");
        return 1;
    }
    auto recovered = parse("x").or_else([](const std::string &) -> tl::expected<int, std::string> { return 7; });
    if (!recovered || *recovered != 7) {
        std::printf("or_else failed\n");
        return 1;
    }
    std::printf("expected ok\n");
    return 0;
}
