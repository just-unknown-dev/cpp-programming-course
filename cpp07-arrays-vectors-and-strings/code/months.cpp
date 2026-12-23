#include <array>
#include <print>

int main() {
    std::array<int, 12> days{31, 28, 31, 30, 31, 30,
                             31, 31, 30, 31, 30, 31};
    std::println("February: {} days", days[1]);
    std::println("{} items", days.size());
    std::println("{} bytes", sizeof(days));
}
