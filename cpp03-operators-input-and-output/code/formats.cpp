#include <print>

int main() {
    double pi = 3.14159265;
    std::println("{}", pi);
    std::println("{:.2f}", pi);
    std::println("[{:>6}]", 42);
    std::println("[{:<6}]", 42);
    std::println("[{:^6}]", 42);
    std::println("[{:06}]", 42);
    std::println("{:x} {:b}", 255, 5);
}
