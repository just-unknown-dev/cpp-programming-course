#include "fraction.hpp"
#include <cassert>
#include <numeric>
#include <print>

Fraction::Fraction(int top, int bottom)
    : top_{top}, bottom_{bottom} {
    assert(bottom != 0);
    int d = std::gcd(top, bottom);
    if (bottom < 0) d = -d;
    top_ /= d;
    bottom_ /= d;
}

void Fraction::print() const {
    std::println("{}/{}", top_, bottom_);
}

Fraction Fraction::add(Fraction other) const {
    int top = top_ * other.bottom_ + other.top_ * bottom_;
    return Fraction{top, bottom_ * other.bottom_};
}

Fraction Fraction::multiply(Fraction other) const {
    return Fraction{top_ * other.top_,
                    bottom_ * other.bottom_};
}

bool Fraction::equals(Fraction other) const {
    return top_ == other.top_ && bottom_ == other.bottom_;
}
