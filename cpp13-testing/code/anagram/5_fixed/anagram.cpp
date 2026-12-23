#include "anagram.hpp"
#include <array>
#include <cctype>

int slot(unsigned char c) {  // a: 0, b: 1, and so on
    int letter = std::tolower(c);
    if (letter >= 'a' && letter <= 'z') return letter - 'a';
    return -1;  // not a letter
}

bool is_anagram(std::string_view a, std::string_view b) {
    std::array<int, 26> counts{};
    for (char c : a) {
        if (slot(c) >= 0) ++counts[slot(c)];
    }
    for (char c : b) {
        if (slot(c) >= 0) --counts[slot(c)];
    }
    for (int count : counts) {
        if (count != 0) return false;
    }
    return true;
}
