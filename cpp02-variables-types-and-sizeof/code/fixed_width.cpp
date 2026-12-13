#include <cstdint>
#include <print>

int main() {
    std::println("int32_t {}", sizeof(std::int32_t));
    std::println("int64_t {}", sizeof(std::int64_t));
    std::println("uint8_t {}", sizeof(std::uint8_t));
}
