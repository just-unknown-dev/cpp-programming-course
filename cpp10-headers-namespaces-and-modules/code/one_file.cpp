#include <print>

int square(int x) {
    return x * x;
}

int cube(int x) {
    return x * x * x;
}

int main() {
    std::println("{} {}", square(4), cube(4));
}
