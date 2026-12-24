#include <print>

#pragma pack(push, 1)
struct Item {
    char grade;
    double price;
    int count;
};
#pragma pack(pop)

int main() {
    Item item = {'A', 9.99, 3};
    std::println("{} bytes", sizeof(item));
    std::println("price: {}", item.price);
}
