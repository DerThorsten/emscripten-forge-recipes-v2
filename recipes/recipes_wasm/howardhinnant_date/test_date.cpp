#include <date/date.h>
#include <chrono>
#include <cstdio>
#include <sstream>

int main() {
    using namespace date;
    auto d = year{2024} / feb / 29;
    if (!d.ok()) {
        std::printf("2024-02-29 should be valid\n");
        return 1;
    }
    if ((year{2023} / feb / 29).ok()) {
        std::printf("2023-02-29 should be invalid\n");
        return 1;
    }
    sys_days a = year{2024} / mar / 1;
    sys_days b = year{2024} / feb / 1;
    if ((a - b).count() != 29) {
        std::printf("wrong day count\n");
        return 1;
    }
    std::ostringstream out;
    out << a;
    if (out.str() != "2024-03-01") {
        std::printf("wrong format: %s\n", out.str().c_str());
        return 1;
    }
    if (weekday{sys_days{year{2000} / jan / 1}} != sat) {
        std::printf("wrong weekday\n");
        return 1;
    }
    std::printf("date ok\n");
    return 0;
}
