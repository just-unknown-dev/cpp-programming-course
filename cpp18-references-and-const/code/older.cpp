#include <print>

int main() {
    const int limit = 100;
    int* p = const_cast<int*>(&limit);
    *p = 150;
    std::println("in memory: {}", *p);
    std::println("doubled: {}", limit * 2);
}
