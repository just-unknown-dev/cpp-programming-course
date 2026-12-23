#include "biggest.hpp"

int biggest(const std::vector<int>& numbers) {
    int best = -1000;
    for (int n : numbers) {
        if (n > best) best = n;
    }
    return best;
}
