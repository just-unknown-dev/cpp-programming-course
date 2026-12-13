#include <print>

int main() {
    int a = 3, b = 7;
    a = b;
    b = a;
    std::println("a = {}, b = {}", a, b);
}
