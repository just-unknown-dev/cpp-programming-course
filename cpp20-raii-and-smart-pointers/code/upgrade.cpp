#include <memory>
#include <print>
#include <utility>

int main() {
    auto one = std::make_unique<int>(95);
    std::shared_ptr<int> many = std::move(one);
    std::println("{}, owners: {}", *many, many.use_count());
}
