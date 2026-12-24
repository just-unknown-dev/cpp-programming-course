#include <print>
#include <vector>

int main() {
    std::vector<int> scores = {40, 50, 35};

    auto copy = scores[1];
    copy += 5;
    std::println("{} copy: {}", scores, copy);

    auto& item = scores[1];
    item += 5;
    std::println("{} item: {}", scores, item);
}
