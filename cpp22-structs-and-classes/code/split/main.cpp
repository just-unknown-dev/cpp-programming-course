#include "fraction.hpp"
#include <print>

int main() {
    Fraction cake{6, 8};
    cake.print();
    std::println("cake left: {}%", cake.percent());
}
