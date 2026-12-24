#include <print>
#include <string>

struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};

struct House {
    Noisy kitchen{"kitchen"};
    Noisy garden{"garden"};

    House() { std::println("house: open"); }
    ~House() { std::println("house: closed"); }
};

int main() {
    House house;
    std::println("dinner");
}
