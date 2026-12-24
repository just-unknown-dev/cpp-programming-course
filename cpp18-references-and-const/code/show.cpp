#include <print>

void add_bonus(int& score) { score += 5; }

void show(const int& score) { std::println("{}", score); }

int main() {
    int ada = 40;
    add_bonus(ada);
    show(ada);
    show(ada + 10);
    show(100);
}
