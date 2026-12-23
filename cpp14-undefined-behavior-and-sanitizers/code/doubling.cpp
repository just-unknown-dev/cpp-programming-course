#include <print>

int main() {
    for (int n = 1; n > 0; n = n * 2) {
        std::println("{}", n);
    }
}
