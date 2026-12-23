#include <algorithm>
#include <print>
#include <string>
#include <vector>

struct Player { std::string name; int score; };

bool higher(const Player& a, const Player& b) {
    return a.score > b.score;
}

int main() {
    std::vector<Player> players{{"Lin", 85}, {"Ada", 90}};
    std::sort(players.begin(), players.end(), higher);
    std::println("first: {}", players[0].name);
}
