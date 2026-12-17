#include <print>

int main() {
    std::println("{}", static_cast<int>(3.99));
    std::println("{}", static_cast<int>(-3.99));
    std::println("{}", 'A' + 1);
    std::println("{}", static_cast<char>('A' + 1));
}
