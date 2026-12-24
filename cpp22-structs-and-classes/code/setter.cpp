#include <print>

class Fraction {
public:
    int percent() const {
        return 100 * top_ / bottom_;
    }
    int bottom() const { return bottom_; }
    void set_bottom(int value) { bottom_ = value; }

private:
    int top_ = 3;
    int bottom_ = 4;
};

int main() {
    Fraction cake;
    cake.set_bottom(0);
    std::println("cake left: {}%", cake.percent());
}
