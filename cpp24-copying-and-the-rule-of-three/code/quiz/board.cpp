#include <print>
#include <string_view>

class Board {
public:
    Board() : cells_{new char[9]} {
        for (int i = 0; i < 9; ++i) cells_[i] = '.';
    }
    ~Board() { delete[] cells_; }

    void play(int i, char who) { cells_[i] = who; }
    void print() const {
        std::println("{}", std::string_view{cells_, 9});
    }

private:
    char* cells_;
};

int main() {
    Board board;
    Board next = board;
    next.play(4, 'X');
    board.print();
}
