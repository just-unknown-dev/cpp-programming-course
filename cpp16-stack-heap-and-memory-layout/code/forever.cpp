#include <print>

void show(int level, const void* where) {
    std::println(stderr, "level {}: {}", level, where);
}

void down(int level) {
    int here = level;
    show(level, &here);
    down(level + 1);
}

int main() {
    down(1);
}
