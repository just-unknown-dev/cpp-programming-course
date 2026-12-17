#include <iostream>

int main() {
    long long sum = 0;
    int x = 0;
    while (std::cin >> x) {
        sum += x;
    }
    std::cout << sum << '\n';
}
