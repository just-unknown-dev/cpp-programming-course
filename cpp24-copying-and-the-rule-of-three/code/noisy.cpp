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

int main() {
    Noisy ada{"Ada"};
    Noisy twin = ada;
    std::println("main is done");
}
