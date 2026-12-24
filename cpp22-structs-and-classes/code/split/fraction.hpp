#pragma once

// The bottom is always above zero, and the fraction
// is always as short as possible.
class Fraction {
public:
    Fraction(int top, int bottom);

    int percent() const { return 100 * top_ / bottom_; }
    void print() const;
    Fraction add(Fraction other) const;
    Fraction multiply(Fraction other) const;
    bool equals(Fraction other) const;

private:
    int top_;
    int bottom_;
};
