#include <print>
#include <string>

void show(int n) {
    std::println("int: {}", n);
}
void show(double d) {
    std::println("double: {}", d);
}
void show(const std::string& text) {
    std::println("text: {}", text);
}

int main() {
    show(42);
    show(2.5);
    show("hello");
}
