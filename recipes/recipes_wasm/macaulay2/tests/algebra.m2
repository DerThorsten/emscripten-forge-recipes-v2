-- One check for each of the larger libraries, with known results.
R = QQ[x,y,z];
-- Groebner basis (Macaulay2's own and, with TBB, the F4 algorithm)
I = ideal(x^2-y, x^3-z);
assert(gens gb I == matrix{{y^2-x*z, x*y-z, x^2-y}});
S = ZZ/101[a..f];
J = minors(2, matrix{{a,b,c},{d,e,f}} | matrix{{b^2},{e*f}});
assert(ideal gens gb(J, Algorithm => LinearAlgebra) == ideal gens gb ideal J_*);
-- free resolution of the twisted cubic
T = ZZ/32003[s_0..s_3];
C = res minors(2, matrix{{s_0,s_1,s_2},{s_1,s_2,s_3}});
assert(apply(3, i -> rank C_i) == {1,3,2});
-- (with TBB, if there are threads)
C = freeResolution(ideal random(T^1, T^{4:-2}), Strategy => Nonminimal, ParallelizeByDegree => true);
assert(C.dd^2 == 0);
assert(sum(5, i -> (-1)^i * rank C_i) == 0);
-- factory
assert(#factor(x^6-y^6) == 4);
assert(value factor(x^6-y^6) == x^6-y^6);
-- flint
assert(value factor(2^89+3) == 2^89+3);
-- LAPACK
e = sort apply(eigenvalues matrix{{2.,1.},{1.,3.}}, realPart);
assert(abs(e#0 - (5-sqrt 5)/2) < 1e-12 and abs(e#1 - (5+sqrt 5)/2) < 1e-12);
A = matrix{{1.,2.},{3.,4.},{5.,6.}};
(D,U,V) = SVD A;
assert(norm(A - U * (diagonalMatrix(RR_53, 3, 2, D)) * V) < 1e-12);
-- mpsolve
U = QQ[t];
assert(#select(roots(t^5-1), r -> abs(r^5-1) < 1e-10) == 5);
-- the packaged documentation
assert(#toString help "ideal" > 100);
print "all checks passed";
exit 0
