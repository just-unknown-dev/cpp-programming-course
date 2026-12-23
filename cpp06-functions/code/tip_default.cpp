#include <print>

double with_tip(double bill, double percent = 10.0) {
    double tip = bill * percent / 100;
    return bill + tip;
}

int main() {
    std::println("{:.2f}", with_tip(40.0));
    std::println("{:.2f}", with_tip(40.0, 15.0));
}
