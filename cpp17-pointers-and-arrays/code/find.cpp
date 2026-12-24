#include <print>
#include <string>

struct Player { std::string name; int score; };
Player team[3] = {{"Ada", 90}, {"Alan", 72}, {"Grace", 85}};

Player* find(const std::string& name) {
    for (Player& player : team) {
        if (player.name == name) return &player;
    }
    return nullptr;
}

int main() {
    Player* p = find("Grace");
    if (p != nullptr) p->score += 10;
    std::println("Grace: {}", team[2].score);
    std::println("Bob: {}", find("Bob") != nullptr);
}
