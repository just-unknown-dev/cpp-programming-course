#include <print>

struct Fraction {
    int top;
    int bottom;

    int percent() { return 100 * top / bottom; }
};

int main() {
    const Fraction cake{3, 4};
    std::println("{}%", cake.percent());
}
