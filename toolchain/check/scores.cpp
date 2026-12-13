#include <print>
#include <vector>

int sum(const std::vector<int>& v) {
    int total = 0;
    for (int x : v) total += x;
    return total;
}

int main() {
    std::vector<int> scores{90, 75, 88};
    std::println("total = {}", sum(scores));
}
