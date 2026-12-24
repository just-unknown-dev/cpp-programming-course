#include <print>

struct Point {
    double x;
    double y;
};

int main() {
    Point corner{0, 0};
    corner.x = -2.5;
    std::println("{}, {}", corner.x, corner.y);
}
