#include <print>

int power(int base, int exp, int& count) {
    if (exp == 0) return 1;
    int half = power(base, exp / 2, count);
    int result = half * half % 1000;
    ++count;
    if (exp % 2 == 1) {
        result = result * base % 1000;
        ++count;
    }
    return result;
}

int main() {
    int count = 0;
    int last = power(2, 1'000'000'000, count);
    std::println("{}, {} multiplications", last, count);
}
