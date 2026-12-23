#include "temperature.hpp"

double temperature::to_fahrenheit(double celsius) {
    return celsius * 9 / 5 + 32;
}

double temperature::to_celsius(double fahrenheit) {
    return (fahrenheit - 32) * 5 / 9;
}
