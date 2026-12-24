#include <print>

struct Item {
    double price;   // 8 bytes
    int count;      // 4 bytes
    char grade;     // 1 byte
};

int main() {
    std::println("{}", sizeof(Item));
}
