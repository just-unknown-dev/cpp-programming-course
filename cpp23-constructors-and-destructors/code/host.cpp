#include <print>
#include <string>

struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};

void greet() {
    static Noisy host{"host"};
    std::println("welcome");
}

int main() {
    std::println("main starts");
    greet();
    greet();
    std::println("main is done");
}
