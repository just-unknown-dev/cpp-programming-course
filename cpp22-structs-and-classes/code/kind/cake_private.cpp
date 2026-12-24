#include <print>

struct Cake {
private:
    int slices = 8;
};

int main() {
    Cake cake;
    std::println("{}", cake.slices);
}
