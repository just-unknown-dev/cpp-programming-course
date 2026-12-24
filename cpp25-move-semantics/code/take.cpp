#include <print>
#include <string>
#include <utility>

void take(const std::string&) {
    std::println("I only look");
}
void take(std::string&&) {
    std::println("I may take it");
}

int main() {
    std::string ada = "Ada";
    const std::string ben = "Ben";

    take(ada);
    take(std::string{"Cleo"});
    take(std::move(ada));
    take(std::move(ben));
}
