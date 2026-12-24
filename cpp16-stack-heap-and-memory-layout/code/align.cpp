#include <print>

int main() {
    std::println("char:   {}", alignof(char));
    std::println("int:    {}", alignof(int));
    std::println("double: {}", alignof(double));
}
