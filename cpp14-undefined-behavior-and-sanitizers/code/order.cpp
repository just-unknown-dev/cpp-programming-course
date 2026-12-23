#include <print>

int step(int n) {
    std::print("step {}, ", n);
    return n;
}

int add(int a, int b) { return a + b; }

int main() {
    std::println("sum {}", add(step(1), step(2)));
}
