#include <chrono>
#include <print>
#include <vector>

using Clock = std::chrono::steady_clock;
using Ms = std::chrono::duration<double, std::milli>;

struct Player {
    static inline int copies = 0;
    std::vector<int> scores;

    Player() : scores(10) {}
    Player(const Player& other) : scores{other.scores} {
        ++copies;
    }
    Player(Player&& other) noexcept
        : scores{std::move(other.scores)} {}
};

int main() {
    std::vector<Player> players(1'000'000);

    auto start = Clock::now();
    players.push_back(Player{});
    Ms time = Clock::now() - start;

    std::println("{} copies", Player::copies);
    std::println("{:.1f} ms", time.count());
}
