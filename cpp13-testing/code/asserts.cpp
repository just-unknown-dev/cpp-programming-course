#include "biggest.hpp"
#include <cassert>
#include <print>

int main() {
    assert(biggest({3, 9, 2}) == 9);
    assert(biggest({-3, -7, -1}) == -1);
    assert(biggest({5}) == 5);
    std::println("all good");
}
