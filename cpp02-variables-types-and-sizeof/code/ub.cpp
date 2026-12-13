#include <print>

bool bigger(int x) {
    return x + 1 > x;
}

int main() {
    std::println("{}", bigger(2'147'483'647));
}
