#include <print>

struct Fraction {
    int top;
    int bottom;
}

int main() {
    Fraction cake{3, 4};
    std::println("{}/{}", cake.top, cake.bottom);
}
