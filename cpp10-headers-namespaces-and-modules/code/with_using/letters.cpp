#include <print>
#include <string_view>
using namespace std;

int size(std::string_view word) {
    return word.size();
}

int main() {
    int n = size("hello");
    std::println("{} letters", n);
}
