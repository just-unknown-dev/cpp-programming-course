#include <print>

struct Cake {
    int slices = 8;
};

int main() {
    Cake cake;
    std::println("{}", cake.slices);
}
