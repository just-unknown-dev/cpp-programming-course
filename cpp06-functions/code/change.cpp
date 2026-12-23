#include <print>

void change(int a, int& b) {
    a = 10;
    b = 20;
}

int main() {
    int x = 1, y = 2;
    change(x, y);
    std::println("{} {}", x, y);
}
