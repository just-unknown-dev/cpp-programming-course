#include <memory>
#include <print>

int main() {
    auto ada = std::make_unique<int>(95);
    auto winner = ada;
    std::println("winner: {}", *winner);
}
