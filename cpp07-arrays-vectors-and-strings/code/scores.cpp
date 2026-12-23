#include <print>
#include <vector>

int main() {
    std::vector<int> scores{72, 85, 90, 64, 78};
    std::println("first: {}", scores[0]);
    std::println("last: {}", scores[4]);
    scores[1] = 88;
    std::println("{}", scores);
}
