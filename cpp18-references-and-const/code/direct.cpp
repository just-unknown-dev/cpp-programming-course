#include <print>

int main() {
    int ada = 40;
    const int& score = ada + 5;
    std::println("score: {}", score);
}
