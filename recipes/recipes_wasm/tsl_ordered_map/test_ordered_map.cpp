#include <tsl/ordered_map.h>
#include <tsl/ordered_set.h>
#include <cstdio>
#include <string>
#include <vector>

int main() {
    tsl::ordered_map<std::string, int> m;
    m["zeta"] = 1;
    m["alpha"] = 2;
    m["mid"] = 3;
    m["alpha"] = 20;

    std::vector<std::string> keys;
    for (const auto &kv : m) keys.push_back(kv.first);
    if (keys != std::vector<std::string>{"zeta", "alpha", "mid"} || m.at("alpha") != 20) {
        std::printf("order lost\n");
        return 1;
    }

    m.erase("alpha");
    keys.clear();
    for (const auto &kv : m) keys.push_back(kv.first);
    if (keys != std::vector<std::string>{"zeta", "mid"}) {
        std::printf("erase broke order\n");
        return 1;
    }

    tsl::ordered_set<int> s{5, 3, 9, 3};
    std::vector<int> vals(s.begin(), s.end());
    if (vals != std::vector<int>{5, 3, 9}) {
        std::printf("set order lost\n");
        return 1;
    }
    std::printf("ordered_map ok\n");
    return 0;
}
