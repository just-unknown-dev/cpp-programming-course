#include <print>
#include <string>
#include <string_view>

std::string full_name() {
    return "Grace Brewster Murray Hopper";
}

int main() {
    std::string_view view = full_name();
    std::println("{}", view);
}
