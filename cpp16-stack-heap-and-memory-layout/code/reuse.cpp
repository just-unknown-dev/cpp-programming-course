#include <print>
#include <string_view>

void show(std::string_view name, const void* where) {
    std::println("{:<10} {}", name, where);
}

void monday() {
    int coffee = 3;
    show("coffee", &coffee);
}

void tuesday() {
    int tea = 5;
    show("tea", &tea);
}

int main() {
    monday();
    tuesday();
}
