#include <eventpp/callbacklist.h>
#include <eventpp/eventdispatcher.h>
#include <cstdio>
#include <string>

int main() {
    int sum = 0;
    eventpp::CallbackList<void(int)> cl;
    cl.append([&sum](int x) { sum += x; });
    cl.append([&sum](int x) { sum += 10 * x; });
    cl(2);
    if (sum != 22) {
        std::printf("callback list: %d\n", sum);
        return 1;
    }

    std::string got;
    eventpp::EventDispatcher<int, void(const std::string &)> d;
    d.appendListener(3, [&got](const std::string &s) { got += s; });
    d.dispatch(3, "hello");
    d.dispatch(4, "ignored");
    if (got != "hello") {
        std::printf("dispatcher: %s\n", got.c_str());
        return 1;
    }
    std::printf("eventpp ok\n");
    return 0;
}
