#include <print>

int main() {
    int score = 90;
    int other = 72;
    int* p = &score;
    std::println("*p: {}", *p);

    *p = 95;
    std::println("score: {}", score);

    p = &other;
    std::println("*p: {}", *p);
    std::println("score: {}", score);
}
