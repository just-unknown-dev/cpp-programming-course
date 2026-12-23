#include <print>
#include <vector>

int main() {
    std::vector<int> codes{4071, 1180};
    std::size_t i = 0;
    while (i < codes.size() &&
           codes[i] != 7777) {
        ++i;
    }
    std::println("stopped at {}", i);
}
