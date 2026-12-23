#include <print>

long long factorial(int n) {
    if (n <= 1) return 1;
    return n * factorial(n - 1);
}

int main() {
    std::println("5! = {}", factorial(5));
}
