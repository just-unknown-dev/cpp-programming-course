#include <print>

int* make_score(int points) {
    int* score = new int{points};
    return score;
}

int main() {
    int* ada = make_score(95);
    std::println("ada: {}", *ada);
    delete ada;
}
