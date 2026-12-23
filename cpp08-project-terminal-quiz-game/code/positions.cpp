#include <algorithm>
#include <print>
#include <random>
#include <vector>

// How many numbers has this engine handed out so far?
int position(const std::mt19937& rng) {
    std::mt19937 fresh{231};
    int n = 0;
    while (fresh != rng) {
        fresh.discard(1);
        ++n;
    }
    return n;
}

void shuffle_copy(std::mt19937 rng) {
    std::vector<int> options{1, 2, 3};
    std::ranges::shuffle(options, rng);
}

void shuffle_ref(std::mt19937& rng) {
    std::vector<int> options{1, 2, 3};
    std::ranges::shuffle(options, rng);
}

int main() {
    std::mt19937 rng{231};
    std::vector<int> questions(10);
    std::ranges::shuffle(questions, rng);
    std::print("copied:       {}", position(rng));
    for (int i = 0; i < 5; ++i) {
        shuffle_copy(rng);
        std::print(" {}", position(rng));
    }
    std::print("\nby reference: {}", position(rng));
    for (int i = 0; i < 5; ++i) {
        shuffle_ref(rng);
        std::print(" {}", position(rng));
    }
    std::println("");
}
