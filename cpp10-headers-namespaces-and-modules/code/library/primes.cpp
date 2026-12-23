#include "mathx.hpp"
#include <print>

int main() {
    for (int n = 2; n < 30; ++n) {
        if (mathx::is_prime(n)) std::print("{} ", n);
    }
    std::println("");
}
