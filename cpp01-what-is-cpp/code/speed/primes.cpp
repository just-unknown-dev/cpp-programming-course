#include <print>

int main() {
    int count = 0;
    for (int n = 2; n < 2'000'000; ++n) {
        bool prime = true;
        for (int d = 2; d * d <= n; ++d) {
            if (n % d == 0) { prime = false; break; }
        }
        if (prime) ++count;
    }
    std::println("{} primes below 2,000,000", count);
}
