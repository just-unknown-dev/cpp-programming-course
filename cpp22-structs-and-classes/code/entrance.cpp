#include <cassert>
#include <numeric>
#include <print>

class Fraction {
public:
    Fraction(int top, int bottom)
        : top_{top}, bottom_{bottom} {
        assert(bottom != 0);
        int d = std::gcd(top, bottom);
        if (bottom < 0) d = -d;
        top_ /= d;
        bottom_ /= d;
    }

    int percent() const { return 100 * top_ / bottom_; }
    void print() const {
        std::println("{}/{}", top_, bottom_);
    }

private:
    int top_;
    int bottom_;
};

int main() {
    Fraction{2, 4}.print();
    Fraction{50, 100}.print();
    Fraction{1, -2}.print();
}
