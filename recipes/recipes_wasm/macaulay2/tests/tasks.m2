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

-- the same results as without tasks
f = p -> (
    R := ZZ/p[x,y,z];
    I := ideal(x^3+y^2*z+1, y^3-x*z^2, z^4+x*y-2);
    (degree I, numgens source gens gb I));
primes = {101, 103, 107, 109, 113, 127};
t = apply(primes, p -> schedule(f, p));
while not all(t, isReady) do nanosleep 1000000;
assert(apply(t, taskResult) == apply(primes, f));
assert(parallelApply(1..50, i -> i^20) === apply(1..50, i -> i^20));
print "all checks passed";
exit 0
