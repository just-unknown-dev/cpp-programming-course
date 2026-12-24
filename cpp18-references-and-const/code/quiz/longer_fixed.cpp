#include <print>
#include <string>

const std::string& longer(const std::string& a,
                          const std::string& b) {
    return a.size() >= b.size() ? a : b;
}

int main() {
    std::string ada = "Ada";
    std::string three = longer(ada, "Barbara");
    std::println("three: {}", three);
}
