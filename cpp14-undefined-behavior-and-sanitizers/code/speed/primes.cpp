#include <print>
#include <vector>

int count_primes(int limit) {
    std::vector<char> crossed(limit + 1);
    int primes = 0;
    for (int n = 2; n <= limit; ++n) {
        if (crossed[n]) continue;
        ++primes;
        for (long long m = 2LL * n; m <= limit; m += n) {
            crossed[m] = 1;
        }
    }
    return primes;
}

int main() {
    int primes = 0;
    for (int round = 0; round < 200; ++round) {
        primes = count_primes(1'000'000);
    }
    std::println("{} primes", primes);
}
