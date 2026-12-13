#include <print>
#include <thread>

int counter = 0;

int main() {
    auto work = [] { for (int i = 0; i < 100000; ++i) ++counter; };
    std::thread a(work), b(work);
    a.join();
    b.join();
    std::println("counter = {}", counter);
}
