#include <print>
#include <vector>

double average(const std::vector<int>& scores) {
    if (scores.empty()) { return 0.0; }
    double total = 0;
    for (int s : scores) { total += s; }
    return total / scores.size();
}

int main() {
    std::println("{}", average({72, 85, 90, 64, 78}));
    std::println("{}", average({}));
}
