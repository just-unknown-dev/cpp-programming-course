#include <print>

class Fraction {
public:
    int percent() const {
        return 100 * top_ / bottom_;
    }
    int bottom() const { return bottom_; }

private:
    int top_ = 3;
    int bottom_ = 4;
};

int main() {
    Fraction cake;
    cake.bottom() = 0;
    std::println("cake left: {}%", cake.percent());
}
