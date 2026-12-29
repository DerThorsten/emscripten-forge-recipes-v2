-- Without threads a task is refused, instead of never running
r = try (schedule(() -> 1); "scheduled") else "refused";
assert(r === "refused");
print "all checks passed";
exit 0
