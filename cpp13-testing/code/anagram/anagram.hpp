#pragma once
#include <string_view>

// Do a and b use the same letters, the same number of times?
// Capitals count as small letters; anything that isn't a
// letter from a to z is ignored.
bool is_anagram(std::string_view a, std::string_view b);
