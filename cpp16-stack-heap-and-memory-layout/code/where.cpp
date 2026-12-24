#include <print>
#include <string_view>
#include <vector>

int visits = 0;

void show(std::string_view name, const void* where) {
    std::println("{:<10} {}", name, where);
}

int main() {
    int age = 21;
    std::vector<int> scores = {72, 85, 90};
    show("show()", reinterpret_cast<void*>(&show));
    show("visits", &visits);
    show("scores[0]", &scores[0]);
    show("age", &age);
}
