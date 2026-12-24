#include <print>
#include <string>
#include <string_view>
#include <vector>

void show(std::string_view name, const void* where) {
    std::println("{:<10} {}", name, where);
}

int games = 0;

void play(int round) {
    static int best = 0;
    std::vector<int> points(5);
    std::string name = "Grace";

    show("games", &games);
    show("round", &round);
    show("best", &best);
    show("points", &points);
    show("points[0]", &points[0]);
    show("name[0]", &name[0]);
}

int main() {
    play(1);
}
