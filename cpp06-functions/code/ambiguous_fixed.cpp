#include <print>

void show(int n) {
    std::println("int: {}", n);
}
void show(double d) {
    std::println("double: {}", d);
}
void show(long long n) {
    std::println("long long: {}", n);
}

int main() {
    long long people = 8'200'000'000;
    show(people);
}
