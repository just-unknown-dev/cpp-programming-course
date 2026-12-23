#include <algorithm>
#include <print>
#include <string>
#include <vector>

struct Player { std::string name; int score; };

int main() {
    std::vector<Player> players{{"Lin", 85}, {"Ada", 90}};
    std::sort(players.begin(), players.end());
    std::println("first: {}", players[0].name);
}
