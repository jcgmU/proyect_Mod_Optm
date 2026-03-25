"""
Formulación MILP del RCPSP usando Pyomo.
Variables binarias indexadas por tiempo: x[i,t] = 1 si la tarea i inicia en t.
"""
from __future__ import annotations

import shutil
import time
from typing import Tuple

import pyomo.environ as pyo

from src.model.data import ProjectInstance, compute_time_windows


def check_solver_available(solver_name: str = "glpk") -> bool:
    """
    Verifica si el solver está instalado en el sistema.
    CBC puede instalarse con distintos nombres de binario según el método.
    """
    if solver_name == "glpk":
        return shutil.which("glpsol") is not None
    elif solver_name == "cbc":
        # CBC puede tener distintos nombres según cómo se instaló
        return any(shutil.which(b) is not None for b in ["cbc", "cbclp", "Cbc"])
    return shutil.which(solver_name) is not None


def build_rcpsp_model(instance: ProjectInstance) -> pyo.ConcreteModel:
    """
    Construye el modelo MILP time-indexed para RCPSP.

    Sets:
        I: tareas
        T: periodos de tiempo
        K: recursos renovables

    Variables:
        x[i,t] ∈ {0,1}: tarea i inicia en periodo t
        Cmax ∈ Z+: makespan (objetivo)

    Restricciones:
        C1: Cada tarea inicia exactamente una vez
        C2: Precedencia entre tareas
        C3: Capacidad de recursos por periodo
        C4: Definición del makespan
    """
    model = pyo.ConcreteModel("RCPSP")

    # --- Preprocesamiento: ventanas de tiempo CPM ---
    es, ls = compute_time_windows(instance)
    tasks_by_id = {t.id: t for t in instance.tasks}
    task_ids = [t.id for t in instance.tasks]
    resource_names = [r.name for r in instance.resources]
    capacity = {r.name: r.capacity for r in instance.resources}

    effective_horizon = max(ls[tid] + tasks_by_id[tid].duration for tid in task_ids)

    # --- Sets ---
    model.I = pyo.Set(initialize=task_ids)
    model.T = pyo.RangeSet(0, effective_horizon)
    model.K = pyo.Set(initialize=resource_names)

    # --- Parámetros ---
    model.d = pyo.Param(model.I, initialize={t.id: t.duration for t in instance.tasks})
    model.ES = pyo.Param(model.I, initialize=es)
    model.LS = pyo.Param(model.I, initialize=ls)
    model.R = pyo.Param(model.K, initialize=capacity)

    # Demanda de recursos r[i,k]
    r_init = {}
    for task in instance.tasks:
        for k in resource_names:
            r_init[(task.id, k)] = task.resource_demands.get(k, 0)
    model.r = pyo.Param(model.I, model.K, initialize=r_init)

    # Arcos de precedencia
    arcs = []
    for task in instance.tasks:
        for pred in task.predecessors:
            arcs.append((pred, task.id))
    model.Arcs = pyo.Set(initialize=arcs, dimen=2)

    # --- Variables ---
    model.x = pyo.Var(model.I, model.T, within=pyo.Binary)
    model.Cmax = pyo.Var(within=pyo.NonNegativeIntegers)

    # --- Fijar variables fuera de ventana a 0 ---
    for i in task_ids:
        for t in model.T:
            if t < es[i] or t > ls[i]:
                model.x[i, t].fix(0)

    # --- Objetivo: minimizar makespan ---
    def obj_rule(m):
        return m.Cmax
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    # --- C1: Cada tarea inicia exactamente una vez ---
    def start_once_rule(m, i):
        return sum(m.x[i, t] for t in range(int(m.ES[i]), int(m.LS[i]) + 1)) == 1
    model.start_once = pyo.Constraint(model.I, rule=start_once_rule)

    # --- C2: Precedencia ---
    def precedence_rule(m, i, j):
        start_i = sum(t * m.x[i, t] for t in range(int(m.ES[i]), int(m.LS[i]) + 1))
        start_j = sum(t * m.x[j, t] for t in range(int(m.ES[j]), int(m.LS[j]) + 1))
        return start_i + m.d[i] <= start_j
    model.precedence = pyo.Constraint(model.Arcs, rule=precedence_rule)

    # --- C3: Capacidad de recursos ---
    def resource_rule(m, k, t):
        terms = []
        for i in m.I:
            demand = pyo.value(m.r[i, k])
            if demand > 0:
                s_lo = max(int(m.ES[i]), t - int(m.d[i]) + 1)
                s_hi = min(int(m.LS[i]), t)
                if s_lo <= s_hi:
                    terms.append(
                        demand * sum(m.x[i, s] for s in range(s_lo, s_hi + 1))
                    )
        if not terms:
            return pyo.Constraint.Feasible
        return sum(terms) <= m.R[k]
    model.resource_cap = pyo.Constraint(model.K, model.T, rule=resource_rule)

    # --- C4: Definición del makespan ---
    def makespan_rule(m, i):
        start_i = sum(t * m.x[i, t] for t in range(int(m.ES[i]), int(m.LS[i]) + 1))
        return start_i + m.d[i] <= m.Cmax
    model.makespan_def = pyo.Constraint(model.I, rule=makespan_rule)

    return model


def solve_model(
    model: pyo.ConcreteModel,
    solver_name: str = "glpk",
    time_limit: int = 120,
) -> Tuple[pyo.ConcreteModel, str, float]:
    """
    Resuelve el modelo MILP.

    Returns:
        (model, status_str, elapsed_seconds)
        status_str: "optimal", "feasible", "infeasible", "error"
    """
    solver = pyo.SolverFactory(solver_name)

    if solver_name == "glpk":
        solver.options["tmlim"] = time_limit
    elif solver_name == "cbc":
        solver.options["seconds"] = time_limit

    start = time.time()
    result = solver.solve(model, tee=False)
    elapsed = time.time() - start

    status = result.solver.status
    termination = result.solver.termination_condition

    if termination == pyo.TerminationCondition.optimal:
        status_str = "optimal"
    elif termination == pyo.TerminationCondition.feasible:
        status_str = "feasible"
    elif termination in (
        pyo.TerminationCondition.infeasible,
        pyo.TerminationCondition.infeasibleOrUnbounded,
    ):
        status_str = "infeasible"
    else:
        status_str = "error"

    return model, status_str, elapsed
