#include <climits>
#include <print>

int main(int argc, char**) {
    int big = INT_MAX;
    int r = big + argc;  // argc is 1: signed overflow, undefined behavior
    std::println("{}", r);
}
