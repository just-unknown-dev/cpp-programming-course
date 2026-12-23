#include <print>
#include <vector>

int main() {
    std::vector<int> scores{72, 85, 90, 64};
    int total = 0;
    for (int score : scores) {
        total += score;
    }
    std::println("total: {}", total);
}
