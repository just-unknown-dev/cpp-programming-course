#include <cctype>
#include <iostream>
#include <print>
#include <string>
#include <string_view>

bool is_palindrome(std::string_view s) {
    int left = 0;
    int right = static_cast<int>(s.size()) - 1;
    while (left < right) {
        unsigned char a = s[left];
        unsigned char b = s[right];
        if (!std::isalnum(a)) { ++left; continue; }
        if (!std::isalnum(b)) { --right; continue; }
        if (std::tolower(a) != std::tolower(b)) {
            return false;
        }
        ++left;
        --right;
    }
    return true;
}

int main() {
    std::string line;
    std::getline(std::cin, line);
    std::println("{}", is_palindrome(line));
}
