#include <print>

const int& with_bonus(int score) {
    int total = score + 5;
    return total;
}

int main() {
    const int& ada = with_bonus(40);
    std::println("ada: {}", ada);
}
