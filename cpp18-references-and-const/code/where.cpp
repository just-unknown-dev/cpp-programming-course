#include <print>
#include <string_view>

void show(std::string_view name, const void* where) {
    std::println("{}: {}", name, where);
}

int main() {
    int ada = 40;
    int ben = 50;
    int& best = ada;
    best = ben;
    show("&ada", &ada);
    show("&ben", &ben);
    show("&best", &best);
}
