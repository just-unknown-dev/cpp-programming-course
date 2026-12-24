#include <cstddef>

class Player {
public:
    Player(int id) {
        id_ = id;
        lives_ = 3;
        partner_ = NULL;
    }
    ~Player() {}

private:
    int id_;
    int lives_;
    Player* partner_;
};

int main() {
    Player ada(1);
}
