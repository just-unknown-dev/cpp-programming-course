#include <print>
#include <string>

struct Noisy {
    std::string name;

    explicit Noisy(const std::string& who) : name{who} {
        std::println("{}: hello", name);
    }
    ~Noisy() { std::println("{}: goodbye", name); }
};

int main() {
    Noisy ada{"Ada"};
    {
        Noisy ben{"Ben"};
        Noisy cleo{"Cleo"};
    }
    Noisy dan{"Dan"};
    std::println("main is done");
}
