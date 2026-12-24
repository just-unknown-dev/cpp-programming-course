#include <memory>
#include <print>

[[gnu::noipa]] int look(std::shared_ptr<int> score) {
    return *score;
}

int main() {
    auto ada = std::make_shared<int>(95);
    long long total = 0;
    for (int i = 0; i < 100'000'000; ++i) {
        total += look(ada);
    }
    std::println("{}", total);
}
