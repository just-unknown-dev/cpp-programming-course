#include <print>

int main() {
    int count = 3;
    if (count) {           // any non-zero int is true
        std::println("count is not zero");
    }

    int guess = 7;
    if (7 == guess) {      // a "Yoda condition"
        std::println("You got it!");
    }
}
