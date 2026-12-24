#include <print>
#include <string_view>

void show(std::string_view name, const void* where) {
    std::println("{}: {}", name, where);
}

int main() {
    int scores[5] = {90, 72, 85, 64, 99};
    double prices[2] = {1.5, 2.5};
    int* p = &scores[0];
    double* d = &prices[0];
    show("p    ", p);
    show("p + 1", p + 1);
    show("p + 2", p + 2);
    show("d    ", d);
    show("d + 1", d + 1);
}
