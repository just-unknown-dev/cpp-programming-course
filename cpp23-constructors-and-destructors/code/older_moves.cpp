#include <print>
#include <string>
#include <utility>

struct Without {
    std::string text = "a long text that lives on the heap";
};

struct With {
    std::string text = "a long text that lives on the heap";
    ~With() {}
};

int main() {
    Without a;
    Without b = std::move(a);
    With c;
    With d = std::move(c);
    std::println("without: left behind {}", a.text.size());
    std::println("with:    left behind {}", c.text.size());
}
