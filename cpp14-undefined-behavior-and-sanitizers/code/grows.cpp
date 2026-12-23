#include <print>

bool grows(int x) {
    return x + 1 > x;
}

int main() {
    std::println("{}", grows(2'147'483'647));
}
