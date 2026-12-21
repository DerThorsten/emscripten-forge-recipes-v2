#include <CLI/CLI.hpp>
#include <cstdio>
#include <string>

int main() {
    CLI::App app{"test"};
    int count = 0;
    std::string name;
    bool flag = false;
    app.add_option("-n,--count", count);
    app.add_option("--name", name);
    app.add_flag("-f", flag);

    const char *argv[] = {"prog", "--count", "3", "--name", "wasm", "-f"};
    try {
        app.parse(6, argv);
    } catch (const CLI::ParseError &e) {
        return app.exit(e);
    }
    if (count != 3 || name != "wasm" || !flag) {
        std::printf("wrong: %d %s %d\n", count, name.c_str(), int(flag));
        return 1;
    }
    std::printf("cli11 ok\n");
    return 0;
}
