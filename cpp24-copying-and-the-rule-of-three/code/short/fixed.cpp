#include <print>
#include <vector>

struct Scores {
    std::vector<int> data{95, 80, 72};
};

int main() {
    Scores a;
    Scores b = a;
    std::println("so far, so good");
}
