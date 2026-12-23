// (x+y)^2 in QQ[x,y] has 3 terms and (x+y)^2 - x^2 - y^2 == 2*x*y
#include "CoCoA/library.H"
#include <iostream>

using namespace CoCoA;

int main()
{
  GlobalManager CoCoAFoundations;
  ring P = NewPolyRing(RingQQ(), symbols("x,y"));
  RingElem x = indet(P, 0), y = indet(P, 1);
  RingElem f = power(x + y, 2);
  if (NumTerms(f) != 3 || f - x * x - y * y != 2 * x * y)
  {
    std::cout << "wrong: " << f << std::endl;
    return 1;
  }
  std::cout << f << std::endl;
  return 0;
}
