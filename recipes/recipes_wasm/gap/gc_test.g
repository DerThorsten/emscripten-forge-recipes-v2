# GASMAN test: objects that are only referenced from C locals of the kernel
# (operands of the interpreter, arguments being evaluated, kernel loops) must
# survive a collection. Every check compares against a value computed without
# a collection in between. Prints "GCTEST PASSED" or "GCTEST FAILED".

nfail := 0;
nok := 0;
check := function(name, cond)
    if cond = true then
        nok := nok + 1;
        Print("ok   ", name, "\n");
    else
        nfail := nfail + 1;
        Print("FAIL ", name, "\n");
    fi;
end;

# a fresh list of n large integers (each one a bag of its own)
mk := function(n, k)
    return List([1 .. n], i -> k^40 + i);
end;
# force a full collection, then allocate so that freed space is overwritten
gc := function()
    local junk;
    GASMAN("collect");
    junk := List([1 .. 2000], i -> 7^45 + i);
    return 0;
end;
gcmk := function(n, k)
    gc();
    return mk(n, k);
end;

# 1. binary operator: the left operand lives in a C local of EvalSum while
#    the right operand is evaluated (with a collection)
r := mk(1000, 3) + gcmk(1000, 5);
check("sum, left operand over gc",
      r = List([1 .. 1000], i -> 3^40 + 5^40 + 2 * i));
r := (mk(500, 3) + gcmk(500, 5)) * (gc() + 2) - (mk(500, 11) + gcmk(500, 2));
check("nested arithmetic over gc",
      r = List([1 .. 500], i -> 2 * (3^40 + 5^40 + 2 * i) - (11^40 + 2^40 + 2 * i)));

# 2. function call: evaluated arguments are C locals until the call
r := Concatenation(mk(300, 2), gcmk(300, 3), mk(300, 5), gcmk(300, 7));
check("call arguments over gc",
      Length(r) = 1200 and r[1] = 2^40 + 1 and r[301] = 3^40 + 1
      and r[900] = 5^40 + 300 and r[1200] = 7^40 + 300
      and r = Concatenation(List([2, 3, 5, 7], k -> List([1 .. 300], i -> k^40 + i))));

# 3. list and record literals with a collection in the middle
r := [mk(20, 2), gc(), mk(20, 3), gc(), rec(a := mk(20, 5), b := gc(), c := mk(20, 7))];
check("list/record literal over gc",
      r[1] = List([1 .. 20], i -> 2^40 + i) and r[3] = List([1 .. 20], i -> 3^40 + i)
      and r[5].a = List([1 .. 20], i -> 5^40 + i) and r[5].c = List([1 .. 20], i -> 7^40 + i));

# 4. deep recursion: one pending operand per level, collection at the bottom
deep := function(d)
    if d = 0 then
        gc();
        return mk(50, 2);
    fi;
    return mk(50, d + 2) + deep(d - 1);
end;
expect := List([1 .. 50], i -> Sum([0 .. 200], d -> (d + 2)^40 + i));
check("recursion depth 200 over gc", deep(200) = expect);
check("recursion depth 200 over gc, again", deep(200) = expect);

# 5. many temporaries, references held in locals, partial and full collections
loop := function(n)
    local i, a, b, c, keep, s;
    keep := [];
    s := 0;
    for i in [1 .. n] do
        a := mk(30, i);
        b := List(a, x -> x * x);
        c := Concatenation(a, b, List([1 .. 30], j -> String(a[j])));
        if i mod 7 = 0 then GASMAN("partial"); fi;
        if i mod 50 = 0 then GASMAN("collect"); fi;
        if i mod 10 = 0 then Add(keep, c); fi;
        s := s + a[30] + b[1] + Int(c[90]);
    od;
    return [s, keep];
end;
r := loop(600);
check("loop sum",
      r[1] = Sum([1 .. 600], i -> 2 * (i^40 + 30) + (i^40 + 1)^2));
check("loop kept lists",
      ForAll([1 .. 60], j -> r[2][j][1] = (10 * j)^40 + 1
                         and r[2][j][31] = ((10 * j)^40 + 1)^2
                         and r[2][j][90] = String((10 * j)^40 + 30)));

# 6. kernel work with collections forced from inside: a sort whose
#    comparison function collects, strings, big integer arithmetic
l := List([1 .. 3000], i -> (i * 7919 mod 3001)^30 + 1);
cnt := 0;
Sort(l, function(a, b)
    cnt := cnt + 1;
    if cnt mod 2000 = 0 then gc(); fi;
    return a < b;
end);
check("sort with gc in comparison",
      l = List([1 .. 3000], i -> i^30 + 1));
f := 1;
for i in [1 .. 3000] do
    f := f * i;
    if i mod 500 = 0 then GASMAN("collect"); fi;
od;
check("factorial 3000", f = Factorial(3000) and Length(String(f)) = 9131);
s := "";
for i in [1 .. 3000] do
    Append(s, String(i^20));
    if i mod 400 = 0 then gc(); fi;
od;
check("string building", s = Concatenation(List([1 .. 3000], i -> String(i^20))));

# 7. group theory (stabilizer chains, permutations, orbits)
GASMAN("collect");
check("Size(SymmetricGroup(10))", Size(SymmetricGroup(10)) = 3628800);
g := Group((1,2,3,4,5,6,7,8,9,10,11), (3,7,11,8)(4,10,5,6),
           (1,12)(2,11)(3,6)(4,8)(5,9)(7,10));
check("Size(M12)", Size(g) = 95040);
GASMAN("collect");
check("M12 conjugacy classes", Length(ConjugacyClasses(g)) = 15);
g := Group((1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23),
           (3,17,10,7,9)(4,13,14,19,5)(8,18,11,12,23)(15,20,22,21,16),
           (1,24)(2,23)(3,12)(4,16)(5,18)(6,10)(7,20)(8,14)(9,21)(11,17)(13,22)(15,19));
check("Size(M24)", Size(g) = 244823040);
GASMAN("collect");
o := Orbit(g, [1, 2, 3], OnSets);
check("M24 orbit on 3-sets", Length(o) = 2024);
p := ();
for i in [1 .. 20000] do
    p := p * (1, 2 + (i mod 1999)) * (i mod 1500 + 3, 5000);
    if i mod 4000 = 0 then gc(); fi;
od;
q := ();
for i in [1 .. 20000] do
    q := q * (1, 2 + (i mod 1999)) * (i mod 1500 + 3, 5000);
od;
check("permutation products", p = q and LargestMovedPoint(p) = 5000);
check("Size(S10 wr C2)",
      Size(WreathProduct(SymmetricGroup(10), CyclicGroup(IsPermGroup, 2))) = 2 * 3628800^2);
m := List([1 .. 60], i -> List([1 .. 60], j -> (i * j + i + j) mod 101 - 50));
GASMAN("collect");
check("matrix powers", m^6 = (m^2)^3 and m^6 = (m * m * m)^2);
GASMAN("collect");
check("values kept from the start", r[2][60][90] = String(600^40 + 30));

Print("checks ok: ", nok, ", failed: ", nfail, "\n");
if nfail = 0 then
    Print("GCTEST PASSED\n");
else
    Print("GCTEST FAILED\n");
fi;
