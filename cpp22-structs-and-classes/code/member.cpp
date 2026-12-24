#include <print>

struct Fraction {
    int top;
    int bottom;

    int percent() const {
        return 100 * top / bottom;
    }
};

int main() {
    Fraction cake{3, 4};
    Fraction pie{1, 2};
    std::println("cake left: {}%", cake.percent());
    std::println("pie left:  {}%", pie.percent());
}
