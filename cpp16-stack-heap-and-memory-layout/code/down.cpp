#include <print>

void show(int level, const void* where) {
    std::println("level {}: {}", level, where);
}

void down(int level) {
    int here = level;
    show(level, &here);
    if (level < 4) down(level + 1);
}

int main() {
    down(1);
}
