#include <iostream>
#include <print>
#include <string>

int main() {
    std::print("Age? ");
    int age = 0;
    std::cin >> age;
    std::print("Name? ");
    std::string name;
    std::getline(std::cin >> std::ws, name);
    std::println("Hi {}! Next year you'll be {}.", name, age + 1);
}
