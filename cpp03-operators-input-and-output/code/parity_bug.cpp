#include <print>

int main() {
    int n = 6;
    bool even = n & 1 == 0;
    std::println("{}", even);
}
