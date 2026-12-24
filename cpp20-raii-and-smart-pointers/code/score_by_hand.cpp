#include <print>

int main() {
    int* score = new int{42};
    std::println("score: {}", *score);
    *score = 50;
    std::println("score: {}", *score);
    delete score;
}
