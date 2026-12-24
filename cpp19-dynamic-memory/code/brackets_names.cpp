#include <print>
#include <string>

int main() {
    auto* names = new std::string[2]{"Ada", "Bob"};
    std::println("first: {}", names[0]);
    delete names;
}
