#include <cstddef>
#include <print>

struct Item {
    char grade;
    double price;
    int count;
};

int main() {
    Item item = {'A', 9.99, 3};
    std::println("grade: byte {}", offsetof(Item, grade));
    std::println("price: byte {}", offsetof(Item, price));
    std::println("count: byte {}", offsetof(Item, count));
    std::println("{} bytes in all", sizeof(item));
}
