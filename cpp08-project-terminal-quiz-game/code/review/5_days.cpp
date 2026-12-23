#include <print>

bool is_leap(int year) {
    return (year % 4 == 0 && year % 100 != 0) ||
           year % 400 == 0;
}

// The days in a month, 1 to 12. 0: there's no such month.
int days_in_month(int year, int month) {
    switch (month) {
        case 2:
            return is_leap(year) ? 29 : 28;
        case 4: case 6: case 9: case 11:
            return 30;
        default:
            return month >= 1 && month <= 12 ? 31 : 0;
    }
}

int main() {
    std::println("Feb 2024: {}", days_in_month(2024, 2));
    std::println("Feb 1900: {}", days_in_month(1900, 2));
    std::println("Nov 2026: {}", days_in_month(2026, 11));
    std::println("Month 13: {}", days_in_month(2026, 13));
}
