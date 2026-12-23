#include <print>

int add_bonus(int points) {
    if (points + 100 < points) {
        std::println("too many points!");
        return points;
    }
    return points + 100;
}

int main() {
    std::println("{}", add_bonus(2'147'483'600));
}
