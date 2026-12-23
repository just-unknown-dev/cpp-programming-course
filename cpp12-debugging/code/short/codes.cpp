#include <print>
#include <vector>

int main() {
    std::vector<int> codes{4071, 1180};
    int i = 0;
    while (codes[i] != 7777) {
        ++i;
    }
    std::println("index {}", i);
}
