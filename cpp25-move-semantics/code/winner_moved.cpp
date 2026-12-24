#include <print>
#include <string>
#include <utility>

struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    Noisy(const Noisy& other) : name{other.name} {
        std::println("{}: copied", name);
    }
    Noisy(Noisy&& other) noexcept
        : name{std::move(other.name)} {
        std::println("{}: moved", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};

Noisy make_winner() {
    Noisy ada{"Ada"};
    return std::move(ada);
}

int main() {
    Noisy winner = make_winner();
    std::println("main is done");
}
