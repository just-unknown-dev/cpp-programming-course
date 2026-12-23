#include <print>
#include <vector>

int main() {
    std::vector<int> scores{72, 85, 90, 64, 78};
    std::println("sixth score: {}", scores.at(5));
}
