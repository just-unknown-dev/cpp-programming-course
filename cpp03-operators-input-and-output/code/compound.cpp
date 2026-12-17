#include <print>

int main() {
    int x = 10;
    x += 5;  std::println("x += 5  ->  {}", x);
    x *= 2;  std::println("x *= 2  ->  {}", x);
    x -= 6;  std::println("x -= 6  ->  {}", x);
    x /= 4;  std::println("x /= 4  ->  {}", x);
    x %= 4;  std::println("x %= 4  ->  {}", x);
}
