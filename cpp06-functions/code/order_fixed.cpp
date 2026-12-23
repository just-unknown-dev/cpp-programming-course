#include <print>

double with_tip(double bill, double percent);

int main() {
    std::println("{:.2f}", with_tip(40.0, 15.0));
}

double with_tip(double bill, double percent) {
    double tip = bill * percent / 100;
    return bill + tip;
}
