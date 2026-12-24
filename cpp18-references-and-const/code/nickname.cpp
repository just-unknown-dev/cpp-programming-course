#include <print>
#include <string_view>

void show(std::string_view name, const void* where) {
    std::println("{}: {}", name, where);
}

int main() {
    int ada = 40;
    int& points = ada;
    points += 5;
    std::println("ada: {}", ada);
    show("&ada", &ada);
    show("&points", &points);
}
