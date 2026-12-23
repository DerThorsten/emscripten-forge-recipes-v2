// in a Boolean ring x^2 = x and 2xy = 0, so (x+y)^2 == x + y
#include <polybori.h>
#include <iostream>

using namespace polybori;

int main()
{
  BoolePolyRing ring(3);
  BoolePolynomial x = ring.variable(0), y = ring.variable(1);
  BoolePolynomial p = (x + y) * (x + y);
  std::cout << p << std::endl;
  return p == x + y && p.length() == 2 ? 0 : 1;
}
