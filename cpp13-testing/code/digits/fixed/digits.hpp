#pragma once
#include <vector>

// The digits of n, last one first: 407 gives 7, 0, 4.
inline std::vector<int> digits(int n) {
    std::vector<int> result;
    do {
        result.push_back(n % 10);
        n /= 10;
    } while (n > 0);
    return result;
}
