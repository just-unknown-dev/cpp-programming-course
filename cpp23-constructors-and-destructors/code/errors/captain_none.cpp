#include <print>
#include <string>

struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};

struct Team {
    Noisy captain;

    Team() { captain = Noisy{"Ada"}; }
};

int main() {
    Team team;
}
