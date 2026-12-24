#include <print>
#include <string_view>

void show(std::string_view name, const void* where) {
    std::println("{}: {}", name, where);
}

int main() {
    int score = 90;
    int* p = &score;

    show("&score", &score);
    show("p", p);
    std::println("size of p: {} bytes", sizeof(p));
}
