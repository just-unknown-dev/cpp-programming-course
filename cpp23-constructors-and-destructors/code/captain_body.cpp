#include <print>
#include <string>

struct Noisy {
    std::string name;

    Noisy() : Noisy{"blank"} {}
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
    std::println("the team is ready");
}
