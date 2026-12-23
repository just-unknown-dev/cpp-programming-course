#include <print>

void dive(int depth) {
    if (depth % 50'000 == 0) std::println("call {}", depth);
    dive(depth + 1);
}

int main() {
    dive(1);
}
