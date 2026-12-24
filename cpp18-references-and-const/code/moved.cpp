#include <print>

int main() {
    int ada = 40;
    int ben = 50;
    int* best = &ada;
    best = &ben;
    std::println("ada: {}, ben: {}", ada, ben);
    std::println("best: {}", *best);
}
