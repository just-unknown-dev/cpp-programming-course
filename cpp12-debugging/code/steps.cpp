#include <print>

int main() {
    int steps = 0;
    for (double x = 0.0; x != 1.0; x += 0.1) {
        ++steps;
    }
    std::println("{} steps", steps);
}
