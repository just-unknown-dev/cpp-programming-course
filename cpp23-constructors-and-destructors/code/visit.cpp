#include <print>
#include <string>

struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};

void visit(bool in_a_hurry) {
    Noisy guest{"guest"};
    if (in_a_hurry) return;
    std::println("a cup of tea");
}

int main() {
    visit(true);
    visit(false);
}
