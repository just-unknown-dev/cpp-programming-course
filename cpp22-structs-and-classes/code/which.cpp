#include <print>
#include <string_view>

void show(std::string_view name, const void* where) {
    std::println("{} {}", name, where);
}

struct Fraction {
    int top;
    int bottom;

    void who() const { show(" this:", this); }
};

int main() {
    Fraction cake{3, 4};
    Fraction pie{1, 2};
    show("&cake:", &cake);
    cake.who();
    show(" &pie:", &pie);
    pie.who();
}
