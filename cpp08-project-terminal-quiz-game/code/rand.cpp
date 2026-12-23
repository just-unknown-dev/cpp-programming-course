#include <cstdlib>
#include <print>

int main() {
    for (int i = 0; i < 5; ++i) {
        int die = std::rand() % 6 + 1;
        std::print("{} ", die);
    }
    std::println("");
}
