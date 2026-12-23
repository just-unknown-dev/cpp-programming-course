#include "anagram.hpp"
#include <algorithm>
#include <cctype>
#include <string>

std::string sorted_letters(std::string_view text) {
    std::string letters;
    for (unsigned char c : text) {
        if (std::isalpha(c)) letters += std::tolower(c);
    }
    std::ranges::sort(letters);
    return letters;
}

bool is_anagram(std::string_view a, std::string_view b) {
    return sorted_letters(a) == sorted_letters(b);
}
