#include <cstddef>
#include <print>

struct Item {
    double price;
    int count;
    char grade;
};

int main() {
    Item item = {9.99, 3, 'A'};
    std::println("price: byte {}", offsetof(Item, price));
    std::println("count: byte {}", offsetof(Item, count));
    std::println("grade: byte {}", offsetof(Item, grade));
    std::println("{} bytes in all", sizeof(item));
}
