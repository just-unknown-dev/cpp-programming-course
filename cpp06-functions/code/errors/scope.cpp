#include <print>

void print_line(int dashes) {
    for (int i = 0; i < dashes; ++i) std::print("-");
    std::println();
}

int main() {
    print_line(16);
    std::println("{}", dashes);
}
