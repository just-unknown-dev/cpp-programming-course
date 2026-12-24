#include <print>
#include <string_view>

void show(std::string_view name, const void* where) {
    std::println("{}: {}", name, where);
}

int main() {
    int* ada = new int{95};
    int* bob = new int{40};
    show("ada", ada);
    show("bob", bob);
    delete ada;
    int* cleo = new int{70};
    show("cleo", cleo);
    delete bob;
    delete cleo;
}
