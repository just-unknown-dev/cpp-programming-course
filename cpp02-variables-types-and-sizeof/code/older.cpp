#include <print>

#define SECONDS_PER_DAY 86400

int main() {
    int a = 5;
    int b(5);
    int c{5};
    std::println("{} {} {} {}", SECONDS_PER_DAY, a, b, c);
}
