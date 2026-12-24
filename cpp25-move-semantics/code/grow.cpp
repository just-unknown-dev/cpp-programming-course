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

int main() {
    Noisy ada{"Ada"};
    Noisy ben{"Ben"};
    std::vector<Noisy> team;
    team.push_back(ada);
    team.push_back(ben);
    std::println("main is done");
}
