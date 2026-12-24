#include <print>

struct Item {
    char grade;
    double price;
    int count;
};

int main() {
    std::println("{} bytes", sizeof(Item));
}
