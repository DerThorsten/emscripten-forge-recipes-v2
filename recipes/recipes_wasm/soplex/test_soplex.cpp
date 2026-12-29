// min 2x + 3y, x + 5y >= 100, x >= 15, y >= 20, solved in rational numbers
// (needs a soplex that was built with Boost and GMP)
#include <iostream>
#include "soplex.h"

using namespace soplex;

int main() {
   SoPlex lp;
   lp.setIntParam(SoPlex::VERBOSITY, SoPlex::VERBOSITY_ERROR);
   lp.setRealParam(SoPlex::FEASTOL, 0.0);
   lp.setRealParam(SoPlex::OPTTOL, 0.0);
   lp.setIntParam(SoPlex::SOLVEMODE, SoPlex::SOLVEMODE_RATIONAL);
   lp.setIntParam(SoPlex::SYNCMODE, SoPlex::SYNCMODE_AUTO);
   lp.setIntParam(SoPlex::OBJSENSE, SoPlex::OBJSENSE_MINIMIZE);

   DSVector none(0);
   lp.addColReal(LPCol(2.0, none, infinity, 15.0));
   lp.addColReal(LPCol(3.0, none, infinity, 20.0));
   DSVector row(2);
   row.add(0, 1.0);
   row.add(1, 5.0);
   lp.addRowReal(LPRow(100.0, row, infinity));

   if (lp.optimize() != SPxSolver::OPTIMAL)
      return 1;
   std::cout << "objective: " << lp.objValueRational() << std::endl;
   return lp.objValueRational() == 90 ? 0 : 1;
}
