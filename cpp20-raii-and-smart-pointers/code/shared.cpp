#include <memory>
#include <print>

struct Light {
    ~Light() { std::println("light off"); }
};

int main() {
    auto ada = std::make_shared<Light>();
    std::println("ada comes in: {}", ada.use_count());
    auto ben = ada;
    std::println("ben comes in: {}", ada.use_count());
    auto cleo = ada;
    std::println("cleo comes in: {}", ada.use_count());
    cleo.reset();
    std::println("cleo leaves: {}", ada.use_count());
    ben.reset();
    std::println("ben leaves: {}", ada.use_count());
    ada.reset();
    std::println("ada leaves: {}", ada.use_count());
}
