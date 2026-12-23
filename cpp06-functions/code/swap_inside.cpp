#include <print>

void swap(int a, int b) {
    int temp = a;
    a = b;
    b = temp;
    std::println("inside: a = {}, b = {}", a, b);
}

int main() {
    int a = 1, b = 2;
    std::println("before: a = {}, b = {}", a, b);
    swap(a, b);
    std::println("after:  a = {}, b = {}", a, b);
}
