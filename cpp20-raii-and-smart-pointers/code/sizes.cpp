#include <memory>
#include <print>

int main() {
    int* plain = nullptr;
    std::unique_ptr<int> one;
    std::shared_ptr<int> many;
    std::println("int*:       {}", sizeof(plain));
    std::println("unique_ptr: {}", sizeof(one));
    std::println("shared_ptr: {}", sizeof(many));
}
