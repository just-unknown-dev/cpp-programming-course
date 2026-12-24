#include <print>
#include <string_view>
#include <utility>

class Board {
public:
    Board() : cells_{new char[9]} {
        for (int i = 0; i < 9; ++i) cells_[i] = '.';
    }

    Board(const Board& other) : cells_{new char[9]} {
        for (int i = 0; i < 9; ++i) {
            cells_[i] = other.cells_[i];
        }
        std::println("nine cells copied");
    }

    Board& operator=(const Board& other) {
        Board copy = other;
        std::swap(cells_, copy.cells_);
        return *this;
    }

    Board(Board&& other) noexcept : cells_{other.cells_} {
        other.cells_ = nullptr;
    }

    Board& operator=(Board&& other) noexcept {
        Board taken = std::move(other);
        std::swap(cells_, taken.cells_);
        return *this;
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
    board = std::move(next);
    board.print();
}
