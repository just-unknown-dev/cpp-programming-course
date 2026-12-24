#include <print>

struct Box {
    int area;
    int side;

    explicit Box(int s)
        : side{s}, area{side * side} {}
};

int main() {
    Box box{4};
    std::println("area: {}", box.area);
}
