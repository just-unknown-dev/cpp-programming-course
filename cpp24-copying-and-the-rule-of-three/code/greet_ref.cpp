#include <array>
#include <print>
#include <string>

struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    Noisy(const Noisy& other) : name{other.name} {
        std::println("{}: copied", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};

void greet(const Noisy& guest) {
    std::println("welcome, {}", guest.name);
}

int main() {
    std::array<Noisy, 2> team{Noisy{"Ada"}, Noisy{"Ben"}};
    for (const auto& player : team) {
        greet(player);
    }
    std::println("main is done");
}
