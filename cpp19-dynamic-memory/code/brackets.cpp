#include <print>

int main() {
    int* scores = new int[5]{};
    std::println("first: {}", scores[0]);
    delete scores;
}
