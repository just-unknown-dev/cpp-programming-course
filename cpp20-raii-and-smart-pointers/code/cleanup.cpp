#include <print>

struct Locker {
    ~Locker() { std::println("locker given back"); }
};

void play(int score) {
    Locker locker;
    if (score == 100) return;  // unbeatable
    std::println("played to the end");
}

int main() {
    play(100);
    play(60);
}
