#include <print>

int main() {
    auto count = 42;      // int
    auto price = 4.2;     // double
    auto views = 42LL;    // long long
    auto grade = 'A';     // char
    auto passed = true;   // bool
    std::println("{} {} {} {} {}", sizeof(count), sizeof(price), sizeof(views),
                 sizeof(grade), sizeof(passed));
}
