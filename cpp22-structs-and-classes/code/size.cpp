#include <print>

struct TwoInts {
    int top;
    int bottom;
};

struct Fraction {
    int top;
    int bottom;
    int percent() const { return 100 * top / bottom; }
    void print() const;
};

int main() {
    std::println("without functions: {}", sizeof(TwoInts));
    std::println("with functions:    {}", sizeof(Fraction));
}
