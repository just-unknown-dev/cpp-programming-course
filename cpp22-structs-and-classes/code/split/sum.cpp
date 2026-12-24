#include "fraction.hpp"

int main() {
    const Fraction ada{1, 3};
    const Fraction ben{1, 6};
    ada.add(ben).print();
    Fraction{1, 2}.multiply(Fraction{3, 4}).print();
}
