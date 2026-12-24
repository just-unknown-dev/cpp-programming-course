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
    Noisy* ada = new Noisy{"Ada"};
    Noisy* ben = new Noisy{"Ben"};
    std::println("{}, meet {}", ada->name, ben->name);
    delete ada;
    std::println("main is done");
}
