#include <memory>
#include <print>
#include <string>
#include <utility>

struct Player { std::string name; int score; };

std::unique_ptr<Player> join(const std::string& name) {
    return std::make_unique<Player>(name, 0);
}

void show(const Player* p) {
    if (p == nullptr) std::println("nobody");
    else std::println("{}: {}", p->name, p->score);
}

void retire(std::unique_ptr<Player> player) {
    std::println("bye, {}", player->name);
}

int main() {
    auto grace = join("Grace");
    grace->score = 85;
    show(grace.get());
    retire(std::move(grace));
    show(grace.get());
}
