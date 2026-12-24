#include <memory>
#include <print>
#include <utility>

int main() {
    auto ada = std::make_unique<int>(95);
    auto winner = std::move(ada);
    std::println("winner: {}", *winner);
    std::println("ada is empty: {}", ada == nullptr);
    winner.reset();
    std::println("winner is empty: {}", winner == nullptr);
}
