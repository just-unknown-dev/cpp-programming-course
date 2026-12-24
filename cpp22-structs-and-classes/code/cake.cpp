#include <print>

struct Fraction {
    int top;
    int bottom;
};

int percent(Fraction f) {
    return 100 * f.top / f.bottom;
}

int main() {
    Fraction cake{3, 4};
    std::println("cake left: {}%", percent(cake));
    cake = {0, 0};  // somebody ate the rest
    std::println("The music starts.");
    std::println("Everybody dances.");
    std::println("Everybody goes home.");
    std::println("cake left: {}%", percent(cake));
}
