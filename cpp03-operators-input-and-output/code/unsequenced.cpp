#include <print>

int main() {
    int i = 5;
    int n = i++ + ++i;
    std::println("{}", n);
}
