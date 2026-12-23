#include <iostream>
#include <print>

int main() {
    long long n = 0;
    std::cin >> n;
    bool prime = n >= 2;
    for (long long d = 2; d * d <= n; ++d) {
        if (n % d == 0) {
            prime = false;
            break;
        }
    }
    std::println("{} is {}", n, prime ? "prime" : "not prime");
}
