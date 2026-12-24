#include <print>

void leave(int* score) { delete score; }

int main() {
    int* ada = new int{95};
    leave(ada);
    int* bob = new int{40};
    *ada = 0;
    std::println("bob: {}", *bob);
    delete bob;
}
