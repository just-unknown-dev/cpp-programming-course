#include "mathx.hpp"
#include <print>

int main() {
    long long top = 84, bottom = 126;
    long long g = mathx::gcd(top, bottom);
    std::println("{}/{} = {}/{}", top, bottom,
                 top / g, bottom / g);
}
