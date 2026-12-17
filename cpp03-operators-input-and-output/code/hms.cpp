#include <iostream>
#include <print>

int main() {
    int total = 0;
    std::cin >> total;
    int h = total / 3600;
    int m = total % 3600 / 60;
    int s = total % 60;
    std::println("{:02}:{:02}:{:02}", h, m, s);
}
