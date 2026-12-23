#include <print>
#include <string>
#include <vector>

int main() {
    std::vector<std::string> names;
    names.push_back("Ada");
    names.push_back("Grace");
    names.push_back("Linus");
    std::println("{}", names);
    std::println("{} names", names.size());
    std::println("{} to {}", names.front(), names.back());
    names.pop_back();
    std::println("{}", names);
}
