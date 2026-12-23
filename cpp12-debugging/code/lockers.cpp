#include <print>
#include <vector>

int find_code(const std::vector<int>& codes, int wanted) {
    int i = 0;
    while (codes[i] != wanted) {
        ++i;
    }
    return i;
}

int main() {
    std::vector<int> codes{4071, 1180, 2206, 9513};
    std::println("2206: index {}", find_code(codes, 2206));
    std::println("7777: index {}", find_code(codes, 7777));
}
