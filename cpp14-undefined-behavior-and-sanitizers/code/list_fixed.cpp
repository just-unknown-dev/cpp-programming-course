#include <print>
int guests[4] = {12, 47, 63, 80};

bool on_list(int id) {
    for (int guest : guests)
        if (guest == id) return true;
    return false;
}

int main() {
    std::println("{}", on_list(99));
}
