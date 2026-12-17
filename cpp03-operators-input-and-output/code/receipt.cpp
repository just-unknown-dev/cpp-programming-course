#include <print>

int main() {
    double coffee = 3.5;
    double bagel = 2.25;
    std::println("{:<8}{:>7.2f}", "Coffee", coffee);
    std::println("{:<8}{:>7.2f}", "Bagel", bagel);
    std::println("{:<8}{:>7.2f}", "Total", coffee + bagel);
}
