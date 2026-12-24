#include <print>

int main() {
    int ada = 40;
    const int& view = ada;
    ada += 5;
    std::println("view: {}", view);
}
