#include "roman.hpp"
#include <vector>

std::string roman(int n) {
    const std::vector<int> values = {
        1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1};
    const std::vector<std::string> letters = {
        "M", "CM", "D", "CD", "C", "XC", "L", "XL",
        "X", "IX", "V", "IV", "I"};
    std::string result;
    for (std::size_t i = 0; i < values.size(); ++i) {
        while (n >= values[i]) {
            result += letters[i];
            n -= values[i];
        }
    }
    return result;
}
