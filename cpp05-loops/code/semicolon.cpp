#include <print>

int main() {
    int i = 0;
    for (i = 0; i < 3; ++i);
    {
        std::println("i is {}", i);
    }
}
