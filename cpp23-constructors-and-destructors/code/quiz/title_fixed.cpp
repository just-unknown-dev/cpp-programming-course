#include <print>
#include <string>

class Tag {
public:
    explicit Tag(const std::string& name) : name_{name} {
        std::println("<{}>", name_);
    }
    ~Tag() { std::println("</{}>", name_); }

private:
    std::string name_;
};

int main() {
    Tag title{"title"};
    std::println("Just Known");
}
