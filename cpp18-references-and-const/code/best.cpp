#include <algorithm>
#include <print>

int main() {
    int ada = 40;
    int ben = 50;
    const int& best = std::max(ada + 5, ben + 5);
    std::println("best: {}", best);
}
