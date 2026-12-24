#include <print>
#include <string>
#include <utility>

int main() {
    std::string ada = "Ada has ninety-five points";
    const std::string ben = "Ben has eighty points";

    std::string first = std::move(ada);
    std::string second = std::move(ben);

    std::println("ada: '{}'", ada);
    std::println("ben: '{}'", ben);
}
