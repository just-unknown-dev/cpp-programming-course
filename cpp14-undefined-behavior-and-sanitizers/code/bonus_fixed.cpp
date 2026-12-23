#include <limits>
#include <print>

constexpr int max = std::numeric_limits<int>::max();

int add_bonus(int points) {
    if (points > max - 100) {
        std::println("too many points!");
        return points;
    }
    return points + 100;
}

int main() {
    std::println("{}", add_bonus(2'147'483'600));
}
