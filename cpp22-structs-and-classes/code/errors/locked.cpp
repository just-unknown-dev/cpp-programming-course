#include <print>

class Fraction {
public:
    int percent() const {
        return 100 * top_ / bottom_;
    }

private:
    int top_ = 3;
    int bottom_ = 4;
};

int main() {
    Fraction cake;
    std::println("cake left: {}%", cake.percent());
    cake.bottom_ = 0;
}
