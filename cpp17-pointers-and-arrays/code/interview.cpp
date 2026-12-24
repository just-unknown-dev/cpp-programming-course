#include <print>

int main() {
    int scores[5] = {90, 72, 85, 64, 99};
    int* p = scores;
    std::println("{}", *p++);
    std::println("{}", (*p)++);
    std::println("{}", *p);
}
