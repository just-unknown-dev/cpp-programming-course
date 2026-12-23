#include <iostream>
#include <print>

int main() {
    int year = 0;
    std::cin >> year;
    bool leap = (year % 4 == 0 && year % 100 != 0)
             || year % 400 == 0;
    std::println("{}: {}", year, leap ? "leap" : "not leap");
}
