#include <memory>
#include <print>

int main() {
    std::unique_ptr<int> score = std::make_unique<int>(42);
    std::println("score: {}", *score);
    *score = 50;
    std::println("score: {}", *score);
}
