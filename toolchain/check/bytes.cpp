#include <print>
#include <vector>

int main() {
    std::vector<int> scores{90, 75, 88};
    // three ints: 12 bytes, right?
    std::println("{} bytes", sizeof(scores));
}
