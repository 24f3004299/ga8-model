# Instance FG-D2337ACC11 - OR-Tools CP-SAT model of the reconciled brief
from ortools.sat.python import cp_model

INSTANCE = "FG-D2337ACC11"
M = ["M1","M2","M3","M4","M5","M6"]
J = ["J%d" % i for i in range(1, 19)]
rows = [
 [13,1,12,7,13,8],[11,13,12,9,1,8],[8,12,2,1,13,12],[8,8,8,11,8,2],[7,11,7,8,8,1],[10,7,3,7,8,9],
 [12,7,10,1,10,11],[9,11,13,13,2,11],[9,7,3,13,12,11],[12,2,11,12,11,8],[12,7,12,11,2,13],[2,10,13,13,10,10],
 [11,9,12,1,8,13],[2,12,12,12,13,8],[11,1,10,10,7,12],[2,12,11,11,10,9],[13,11,13,1,7,13],[8,13,8,1,8,13]]
COST = {j: dict(zip(M, r)) for j, r in zip(J, rows)}
# Section B eligibility; Section G waives F, so J13 may use M4
ALLOWED = {"J1":"236","J2":"15","J3":"34","J4":"26","J5":"236","J6":"1356","J7":"245","J8":"125",
 "J9":"2356","J10":"2346","J11":"45","J12":"1345","J13":"346","J14":"14","J15":"246","J16":"124",
 "J17":"456","J18":"346"}
SEPARATE = [("J16","J8"),("J13","J5"),("J11","J18"),("J18","J6"),("J15","J18")]
BEFORE = [("J9","J18"),("J14","J13"),("J1","J3"),("J13","J8")]  # a on strictly lower tier than b

model = cp_model.CpModel()
x = {(j,m): model.NewBoolVar(j+"_"+m) for j in J for m in M}
tier = {j: sum((i+1)*x[j,m] for i,m in enumerate(M)) for j in J}
for j in J:
    model.AddExactlyOne(x[j,m] for m in M)
    for m in M:
        if m[1] not in ALLOWED[j]:
            model.Add(x[j,m] == 0)
for m in M:
    model.Add(sum(x[j,m] for j in J) <= 4)        # Section A
model.Add(sum(x[j,"M1"] for j in J) == 3)         # Section E2
for a,b in SEPARATE:
    for m in M:
        model.AddBoolOr([x[a,m].Not(), x[b,m].Not()])
for a,b in BEFORE:
    model.Add(tier[a] < tier[b])
model.Minimize(sum(COST[j][m]*x[j,m] for j in J for m in M))

solver = cp_model.CpSolver()
status = solver.Solve(model)
assert status == cp_model.OPTIMAL
sol = {j: next(m for m in M if solver.Value(x[j,m])) for j in J}
cost = sum(COST[j][sol[j]] for j in J)

# independent check
assert all(sol[j][1] in ALLOWED[j] for j in J)
assert all(list(sol.values()).count(m) <= 4 for m in M)
assert list(sol.values()).count("M1") == 3
assert all(sol[a] != sol[b] for a,b in SEPARATE)
assert all(int(sol[a][1]) < int(sol[b][1]) for a,b in BEFORE)
print(solver.StatusName(status), cost, sol, {m: list(sol.values()).count(m) for m in M})
