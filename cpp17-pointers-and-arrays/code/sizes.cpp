#include <print>
#include <span>
#include <string>

int main() {
    std::println("int*: {}", sizeof(int*));
    std::println("double*: {}", sizeof(double*));
    std::println("std::string*: {}", sizeof(std::string*));
    std::println("std::span: {}", sizeof(std::span<int>));
}
