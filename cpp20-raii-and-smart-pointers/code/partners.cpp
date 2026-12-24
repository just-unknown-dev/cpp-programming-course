#include <memory>
#include <print>
#include <string>

struct Player {
    std::string name;
    std::shared_ptr<Player> partner;
    ~Player() { std::println("bye, {}", name); }
};

int main() {
    auto ada = std::make_shared<Player>("Ada");
    auto ben = std::make_shared<Player>("Ben");
    ada->partner = ben;
    ben->partner = ada;
    std::println("end of main");
}
