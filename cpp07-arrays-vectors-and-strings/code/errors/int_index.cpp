#include <print>
#include <string>
#include <vector>

int main() {
    std::vector<std::string> names{"Ada", "Grace", "Linus"};
    for (int i = 0; i < names.size(); ++i) {
        std::println("{}. {}", i + 1, names[i]);
    }
}
