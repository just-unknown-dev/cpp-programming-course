#include <print>

bool is_prime(int n) {
    if (n < 2) return false;
    for (long long d = 2; d * d <= n; ++d) {
        if (n % d == 0) return false;
    }
    return true;
}

int main() {
    for (int n = 1; n <= 30; ++n) {
        if (is_prime(n)) std::print("{} ", n);
    }
    std::println();
}
