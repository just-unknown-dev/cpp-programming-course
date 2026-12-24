#include <print>

class Cake {
public:
    int slices = 8;
};

int main() {
    Cake cake;
    std::println("{}", cake.slices);
}
