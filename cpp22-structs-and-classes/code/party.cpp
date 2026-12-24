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
    Fraction cake{3, 4};
    std::println("cake left: {}%", cake.percent());
    cake = {0, 0};  // somebody ate the rest
    std::println("The music starts.");
    std::println("Everybody dances.");
    std::println("Everybody goes home.");
    std::println("cake left: {}%", cake.percent());
}
