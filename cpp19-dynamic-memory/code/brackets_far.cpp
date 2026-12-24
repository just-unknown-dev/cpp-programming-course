#include <print>

void give_back(int* scores) { delete scores; }

int main() {
    int* scores = new int[5]{};
    std::println("first: {}", scores[0]);
    give_back(scores);
}
