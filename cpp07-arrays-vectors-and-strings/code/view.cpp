#include <print>
#include <string>
#include <string_view>

std::string_view first_word(std::string_view text) {
    return text.substr(0, text.find(' '));
}

int main() {
    std::string name = "Ada Lovelace";
    std::println("{}", first_word(name));
    std::println("{}", first_word("Grace Hopper"));
    std::println("{} bytes", sizeof(std::string_view));
}
