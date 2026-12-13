#include <print>
#include <utility>

int main() {
    int a = 3, b = 7;
    int temp = a;
    a = b;
    b = temp;
    std::println("a = {}, b = {}", a, b);
    std::swap(a, b);
    std::println("a = {}, b = {}", a, b);
}
