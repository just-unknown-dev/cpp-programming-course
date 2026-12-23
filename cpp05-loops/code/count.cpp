#include <print>

int main() {
    for (int n : {1000, 2000, 4000}) {
        long long count = 0;
        for (int i = 0; i < n; ++i) {
            for (int j = i; j < n; ++j) {
                ++count;
            }
        }
        std::println("n = {}: {}", n, count);
    }
}
