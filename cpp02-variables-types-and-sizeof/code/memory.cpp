#include <print>

int main() {
    int age = 21;
    double price = 9.99;
    char grade = 'A';
    std::println("age   {}  size {}", static_cast<void*>(&age), sizeof(age));
    std::println("price {}  size {}", static_cast<void*>(&price), sizeof(price));
    std::println("grade {}  size {}", static_cast<void*>(&grade), sizeof(grade));
}
