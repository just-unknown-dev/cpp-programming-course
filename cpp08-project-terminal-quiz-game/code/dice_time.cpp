#include <cstdlib>
#include <ctime>
#include <print>

int main() {
    std::srand(std::time(nullptr));
    for (int i = 0; i < 5; ++i) {
        std::print("{} ", std::rand() % 6 + 1);
    }
    std::println("");
}
