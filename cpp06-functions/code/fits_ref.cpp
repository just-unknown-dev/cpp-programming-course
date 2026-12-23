#include <print>
#include <string>

bool fits(const std::string& text) {
    return text.size() <= 280;
}

int main() {
    std::string text(10'000'000, 'x');  // ten million x's
    int count = 0;
    for (int i = 0; i < 1000; ++i) {
        if (fits(text)) ++count;
    }
    std::println("{} of 1000 fit", count);
}
