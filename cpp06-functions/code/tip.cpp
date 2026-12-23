#include <print>

double with_tip(double bill, double percent) {
    double tip = bill * percent / 100;
    return bill + tip;
}

int main() {
    double dinner = with_tip(40.0, 15.0);
    std::println("dinner: {:.2f}", dinner);
    std::println("coffee: {:.2f}", with_tip(5.0, 20.0));
}
