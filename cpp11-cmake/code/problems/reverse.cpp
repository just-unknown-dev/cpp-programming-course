#include <print>
#include <string>
#include <utility>

std::string reversed(std::string s) {
    int left = 0;
    int right = static_cast<int>(s.size()) - 1;
    while (left < right) {
        std::swap(s[left], s[right]);
        ++left;
        --right;
    }
    return s;
}

int main() {
    std::println("{}", reversed("stressed"));
}
