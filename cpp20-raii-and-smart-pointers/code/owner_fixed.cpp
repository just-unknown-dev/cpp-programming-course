#include <print>

struct Owner {
    int* note;
    Owner(int value) { note = new int{value}; }
    ~Owner() { delete note; }
    Owner(const Owner&) = delete;
    Owner& operator=(const Owner&) = delete;
};

int main() {
    Owner ada{95};
    std::println("ada: {}", *ada.note);
}
