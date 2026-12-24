class Player {
public:
    explicit Player(int id) : id_{id} {}

private:
    int id_;
    int lives_ = 3;
    Player* partner_ = nullptr;
};

int main() {
    Player ada{1};
}
