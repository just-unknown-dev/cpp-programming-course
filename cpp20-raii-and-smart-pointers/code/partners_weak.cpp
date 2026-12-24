#include <memory>
#include <print>
#include <string>

struct Player {
    std::string name;
    std::weak_ptr<Player> partner;
    ~Player() { std::println("bye, {}", name); }
};

void find_partner(const Player& player) {
    auto partner = player.partner.lock();
    if (partner == nullptr) std::println("nobody there");
    else std::println("{} is there", partner->name);
}

int main() {
    auto ada = std::make_shared<Player>("Ada");
    auto ben = std::make_shared<Player>("Ben");
    ada->partner = ben;
    ben->partner = ada;
    find_partner(*ada);
    ben.reset();
    find_partner(*ada);
    std::println("end of main");
}
