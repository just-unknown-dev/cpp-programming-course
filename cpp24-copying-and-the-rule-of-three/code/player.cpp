#include <print>
#include <string>

struct Player {
    std::string name;
    int lives;
};

int main() {
    Player ada{"Ada", 3};
    Player backup = ada;
    ada.lives = 0;
    std::println("ada: {} lives", ada.lives);
    std::println("backup: {} lives", backup.lives);
}
