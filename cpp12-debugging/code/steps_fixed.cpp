#include <print>

int main() {
    int steps = 0;
    for (int cents = 0; cents < 100; cents += 10) {
        ++steps;
    }
    std::println("{} steps", steps);
}
