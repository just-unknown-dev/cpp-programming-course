#include <print>

int next_ticket() {
    static int ticket = 0;
    ++ticket;
    return ticket;
}

int main() {
    std::println("ticket {}", next_ticket());
    std::println("ticket {}", next_ticket());
    std::println("ticket {}", next_ticket());
}
