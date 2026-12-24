#include <print>

struct Item {
    char grade;     // 1 byte
    double price;   // 8 bytes
    int count;      // 4 bytes
};

int main() {
    std::println("{}", sizeof(Item));
}
