#include <print>

int main() {
    int* p = nullptr;
    std::println("p is empty: {}", p == nullptr);
    int score = *p;
    std::println("score: {}", score);
}
