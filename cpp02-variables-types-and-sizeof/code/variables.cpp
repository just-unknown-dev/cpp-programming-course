#include <print>

int main() {
    int age = 21;
    double price = 9.99;
    char grade = 'A';
    bool passed = true;
    long long views = 8'000'000'000;
    std::println("{} {} {} {} {}", age, price, grade, passed, views);
}
