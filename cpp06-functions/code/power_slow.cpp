#include <print>

int power(int base, int exp, int& count) {
    int result = 1;
    for (int i = 0; i < exp; ++i) {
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
