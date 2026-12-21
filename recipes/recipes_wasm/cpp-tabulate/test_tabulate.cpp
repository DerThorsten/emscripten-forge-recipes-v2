#include <tabulate/table.hpp>
#include <cstdio>
#include <sstream>
#include <string>

int main() {
    tabulate::Table t;
    t.add_row({"name", "value"});
    t.add_row({"alpha", "1"});
    t.add_row({"beta", "22"});

    std::ostringstream out;
    out << t;
    const std::string s = out.str();
    if (s.find("alpha") == std::string::npos || s.find("beta") == std::string::npos ||
        s.find("22") == std::string::npos) {
        std::printf("table missing cells:\n%s\n", s.c_str());
        return 1;
    }
    std::printf("%s\ntabulate ok\n", s.c_str());
    return 0;
}
