#include <print>

int main() {
    char grade = 'A';
    std::println("{} {} {}", grade, static_cast<int>(grade), grade + 1);
    std::println("{}", 0.1 + 0.2);
}
