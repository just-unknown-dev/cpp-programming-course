#include <algorithm>
#include <cstdio>

int main() {
    int ada = 40;
    int ben = 50;
    const int& best = std::max(ada + 5, ben + 5);
    std::printf("best: %d\n", best);
}
