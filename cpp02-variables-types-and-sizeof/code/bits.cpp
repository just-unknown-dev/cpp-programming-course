#include <print>

int main() {
    unsigned int bits = 2'147'483'647;
    std::println("{:032b} {}", bits, static_cast<int>(bits));
    bits = bits + 1;
    std::println("{:032b} {}", bits, static_cast<int>(bits));
    unsigned int top = 4'294'967'295;
    std::println("{}", top + 1);
}
