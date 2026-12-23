#include <print>
#include <vector>

// The second-biggest value, or the biggest if every value is
// the same. The list must not be empty.
int second_biggest(const std::vector<int>& values) {
    int biggest = values[0];
    int second = values[0];
    for (int v : values) {
        if (v > biggest) {
            second = biggest;
            biggest = v;
        } else if (v < biggest &&
                   (v > second || second == biggest)) {
            second = v;
        }
    }
    return second;
}

int main() {
    std::println("{}", second_biggest({72, 85, 90, 90}));
    std::println("{}", second_biggest({90, 72}));
    std::println("{}", second_biggest({-3, -7, -1}));
    std::println("{}", second_biggest({5, 5, 5}));
}
