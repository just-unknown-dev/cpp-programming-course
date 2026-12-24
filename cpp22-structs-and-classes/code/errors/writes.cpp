struct Fraction {
    int top;
    int bottom;

    int percent() const {
        top = 100 * top;
        return top / bottom;
    }
};
