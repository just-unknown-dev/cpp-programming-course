#include <iostream>
#include <print>

int main() {
    std::print("How many players? ");
    int n = 0;
    std::cin >> n;
    if (n < 1) return 1;
    int* scores = new int[n]{};
    scores[0] = 95;
    std::println("first: {}", scores[0]);
    std::println("last: {}", scores[n - 1]);
    std::println("the pointer: {} bytes", sizeof(scores));
    delete[] scores;
}
