#include <iostream>
#include <print>
#include <string>

// Asks for a letter until it gets one: a is 0, b is 1...
// Returns -1 if the input ended.
int read_choice(int count) {
    std::string line;
    while (true) {
        std::print("Your answer: ");
        if (!std::getline(std::cin, line)) {
            return -1;
        }
        if (line.size() == 1 && line[0] >= 'a' &&
            line[0] < 'a' + count) {
            return line[0] - 'a';
        }
        std::println("Type one of the letters.");
    }
}

int main() {
    const int pick = read_choice(3);
    if (pick == -1) {
        std::println("\nNo more input.");
    } else {
        std::println("You picked number {}.", pick);
    }
}
