#include <print>

struct Fraction {
    int top;
    int bottom;

    bool equals(Fraction other) const {
        return top == other.top && bottom == other.bottom;
    }
};

int main() {
    Fraction half{1, 2};
    Fraction two_quarters{2, 4};
    std::println("{}", half.equals(two_quarters));
}
