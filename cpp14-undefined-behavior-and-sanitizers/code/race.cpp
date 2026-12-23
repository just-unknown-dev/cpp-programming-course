#include <print>
#include <thread>

int main() {
    int count = 0;
    auto work = [&] {
        for (int i = 0; i < 100'000; ++i) ++count;
    };
    std::thread a(work);
    std::thread b(work);
    a.join();
    b.join();
    std::println("{}", count);
}
