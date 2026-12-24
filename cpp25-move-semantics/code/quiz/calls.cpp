#include <print>
#include <string>
#include <utility>
#include <vector>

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

Noisy make(const std::string& who) { return Noisy{who}; }

int main() {
    Noisy ada{"Ada"};
    const Noisy ben{"Ben"};
    std::vector<Noisy> team;

    Noisy one = ada;
    Noisy two = std::move(ada);
    Noisy three = std::move(ben);
    Noisy four = make("Cleo");
    team.push_back(make("Dan"));
    Noisy&& six = std::move(two);

    std::println("six: {}", six.name);
}
