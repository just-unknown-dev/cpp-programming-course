#include "bars.hpp"
#include "mathx.hpp"
#include <print>

int main() {
    for (int from = 0; from < 500; from += 100) {
        int count = 0;
        for (int n = from; n < from + 100; ++n) {
            if (mathx::is_prime(n)) ++count;
        }
        std::println("{:3} {} {}", from,
                     bars::bar(count), count);
    }
}
