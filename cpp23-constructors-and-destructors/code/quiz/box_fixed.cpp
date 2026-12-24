#include <print>

struct Box {
    int side;
    int area;

    explicit Box(int s)
        : side{s}, area{side * side} {}
};

int main() {
    Box box{4};
    std::println("area: {}", box.area);
}
