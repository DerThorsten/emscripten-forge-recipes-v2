-- Tasks run in threads of their own, at the same time: each of the two waits
-- until the other one has started.
started = new MutableHashTable;
meet = i -> (
    started#i = true;
    n := 0;
    while #started < 2 and n < 30000 do (nanosleep 1000000; n = n+1);
    #started == 2);
t = apply(2, i -> schedule(meet, i));
while not all(t, isReady) do nanosleep 1000000;
assert(apply(t, taskResult) == {true, true});

-- The same Groebner bases as without tasks. The rings are not made in the tasks:
-- ZZ/p[x,y,z] sets the global variables x, y and z.
makeIdeal = p -> (ZZ/p[x,y,z]; ideal(x^3*y+y^2*z+1, x*y^3-x*z^2+y, x^2*z^2+x*y-2));
f = I -> toString gens gb I;
primes = {101, 103, 107, 109, 113, 127};
serial = apply(primes, p -> f makeIdeal p);
assert(numgens source gens gb makeIdeal 101 > 5);
t = apply(apply(primes, makeIdeal), I -> schedule(f, I));
while not all(t, isReady) do nanosleep 1000000;
assert(apply(t, taskResult) == serial);
assert(parallelApply(1..50, i -> i^20) === toList apply(1..50, i -> i^20));

-- from upstream's tests/normal/threads.m2: thread variables, mutexes
threadVariable aaa
r = apply(2, i -> schedule(() -> (aaa = i; nanosleep 100000000; aaa)));
assert(apply(r, taskResult) == {0, 1});
assert(aaa === null);
n = 0;
parallelApply(1..1000, lock(i -> n += 1));
assert(n == 1000);
print "all checks passed";
exit 0
