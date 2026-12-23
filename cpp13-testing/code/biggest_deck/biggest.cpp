#include "biggest.hpp"
#include <cassert>

int biggest(const std::vector<int>& numbers) {
    assert(!numbers.empty());
    int best = numbers[0];
    for (int n : numbers) {
        if (n > best) best = n;
    }
    return best;
}
