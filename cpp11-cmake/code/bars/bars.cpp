#include "bars.hpp"

std::string bars::bar(int length) {
    std::string text;
    for (int i = 0; i < length; ++i) text += '#';
    return text;
}
