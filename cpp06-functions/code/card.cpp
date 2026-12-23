#include <print>

void print_line(int dashes) {
    std::print("+");
    for (int i = 0; i < dashes; ++i) std::print("-");
    std::println("+");
}

int main() {
    print_line(16);
    std::println("| {:<14} |", "Ada Lovelace");
    print_line(16);
}
