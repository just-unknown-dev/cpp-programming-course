#include <print>

int main() {
    for (unsigned int i = 3; i >= 0; --i) {
        std::println("{}", i);
    }
    std::println("Liftoff!");
}
