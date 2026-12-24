#include <memory>
#include <print>

int main() {
    auto grace = std::make_unique<int>(85);
    int* kept = grace.get();
    grace.reset();
    std::println("grace: {}", *kept);
}
