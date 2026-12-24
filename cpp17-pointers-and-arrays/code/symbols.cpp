#include <print>

int main() {
    int score = 90;
    int* p = &score;
    int& r = score;
    int twice = *p * 2;
    std::println("{} {} {}", *p, r, twice);
}
