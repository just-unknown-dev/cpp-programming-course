#include <print>
#include <string>
#include <utility>

int main() {
    std::string a = "Ada has 95 points";
    const std::string b = a;
    std::string x = std::move(a);
    std::string y = std::move(b);
    std::println("a: '{}'", a);
    std::println("b: '{}'", b);
}
