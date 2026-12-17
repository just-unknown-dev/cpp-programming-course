#include <print>

int main() {
    int i = 5;
    int a = i++;
    std::println("a = {}, i = {}", a, i);
    int j = 5;
    int b = ++j;
    std::println("b = {}, j = {}", b, j);
}
