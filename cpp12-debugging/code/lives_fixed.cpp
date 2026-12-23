#include <print>

struct Player {
    int scores[3] = {0, 0, 0};
    int lives = 3;
};

void save_score(Player& p, int round, int points) {
    p.scores[round - 1] = points;
}

int main() {
    Player ada;
    save_score(ada, 1, 120);
    save_score(ada, 2, 80);
    save_score(ada, 3, 250);
    std::println("lives: {}", ada.lives);
}
