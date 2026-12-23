#include <cassert>
#include <print>
#include <vector>

double average(const std::vector<int>& scores) {
    assert(!scores.empty());
    double total = 0;
    for (int score : scores) {
        total += score;
    }
    return total / scores.size();
}

int main() {
    std::vector<int> none;
    std::println("average: {}", average(none));
}
