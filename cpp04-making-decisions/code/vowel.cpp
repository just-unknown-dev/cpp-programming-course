#include <iostream>
#include <print>

int main() {
    std::print("A letter: ");
    char c = ' ';
    std::cin >> c;
    switch (c) {
    case 'a': case 'e': case 'i': case 'o': case 'u':
        std::println("'{}' is a vowel.", c);
        break;
    default:
        std::println("'{}' is not a vowel.", c);
    }
}
