#include <print>
#include <string>

int main() {
    std::string name = "Ada Lovelace";
    std::size_t space = name.find(' ');
    std::println("{}", space);
    std::println("{}", name.substr(0, space));
    std::println("{}", name.substr(space + 1));
    std::println("{}", name.find('x') == std::string::npos);
}
