#include <print>
#include <vector>

int find_code(const std::vector<int>& codes, int wanted) {
    for (std::size_t i = 0; i < codes.size(); ++i) {
        if (codes[i] == wanted) return i;
    }
    return -1;
}

int main() {
    std::vector<int> codes{4071, 1180, 2206, 9513};
    std::println("2206: index {}", find_code(codes, 2206));
    std::println("7777: index {}", find_code(codes, 7777));
}
