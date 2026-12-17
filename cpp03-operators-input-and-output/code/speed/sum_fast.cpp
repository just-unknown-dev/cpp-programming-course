#include <iostream>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    long long sum = 0;
    int x = 0;
    while (std::cin >> x) {
        sum += x;
    }
    std::cout << sum << '\n';
}
