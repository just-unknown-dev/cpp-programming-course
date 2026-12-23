#include <print>
#include <vector>

// The longest run of equal numbers: 1 4 4 4 2 has 3.
int longest_run(const std::vector<int>& numbers) {
    int best = 0;
    int length = 0;
    for (std::size_t i = 0; i < numbers.size(); ++i) {
        if (i > 0 && numbers[i] == numbers[i - 1]) {
            ++length;
        } else {
            length = 1;
        }
        if (length > best) best = length;
    }
    return best;
}

int main() {
    std::println("{}", longest_run({1, 4, 4, 4, 2}));
}
