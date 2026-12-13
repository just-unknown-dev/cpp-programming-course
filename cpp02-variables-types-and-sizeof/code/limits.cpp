#include <limits>
#include <print>

int main() {
    std::println("{}", std::numeric_limits<int>::max());
    std::println("{}", std::numeric_limits<int>::min());
    std::println("{}", std::numeric_limits<long long>::max());
    std::println("{}", std::numeric_limits<unsigned int>::max());
}
