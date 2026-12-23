#include <iostream>

int main() {
    int total = 0;
    for (int score : {72, 85, 90, 64}) {
        total += score;
#ifdef DEBUG
        std::cerr << "total = " << total << '\n';
#endif
    }
    std::cout << "average: " << total / 4.0 << '\n';
}
