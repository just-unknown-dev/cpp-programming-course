#include <print>
#include <string>

struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};

struct Duo {
    Noisy ada;
    Noisy ben;

    Duo() : ben{"Ben"}, ada{"Ada"} {
        std::println("duo: ready");
    }
};

int main() {
    Duo duo;
}
