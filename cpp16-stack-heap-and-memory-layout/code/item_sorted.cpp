#include <print>

struct Item {
    double price;
    int count;
    char grade;
};

int main() {
    std::println("{} bytes", sizeof(Item));
}
