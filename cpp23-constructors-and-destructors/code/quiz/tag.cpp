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
    Tag body{"body"};
    {
        Tag header{"header"};
        std::println("Just Known");
    }
    Tag footer{"footer"};
    std::println("see you next time");
}
