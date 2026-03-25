"""
Estructuras de datos para el problema RCPSP y funciones de preprocesamiento.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class Task:
    """Representa una actividad del proyecto."""
    id: int
    name: str
    duration: int
    resource_demands: Dict[str, int]
    predecessors: List[int] = field(default_factory=list)


@dataclass(frozen=True)
class Resource:
    """Recurso renovable con capacidad por periodo."""
    name: str
    capacity: int


@dataclass(frozen=True)
class ProjectInstance:
    """Instancia completa del RCPSP."""
    tasks: List[Task]
    resources: List[Resource]
    time_horizon: int


def build_default_instance() -> ProjectInstance:
    """
    Proyecto de desarrollo de software con 10 tareas reales + 2 dummy.
    Recursos: Backend(4), Frontend(3), QA(3).
    Dos cadenas paralelas (backend + frontend) que convergen en integración.
    """
    tasks = [
        Task(id=0,  name="START",                duration=0, resource_demands={"Backend": 0, "Frontend": 0, "QA": 0}, predecessors=[]),
        Task(id=1,  name="Diseño Arquitectura",  duration=3, resource_demands={"Backend": 2, "Frontend": 0, "QA": 0}, predecessors=[0]),
        Task(id=2,  name="Diseño BD",            duration=2, resource_demands={"Backend": 1, "Frontend": 0, "QA": 0}, predecessors=[1]),
        Task(id=3,  name="Desarrollo API",       duration=4, resource_demands={"Backend": 3, "Frontend": 0, "QA": 0}, predecessors=[2]),
        Task(id=4,  name="Wireframes UI/UX",     duration=2, resource_demands={"Backend": 0, "Frontend": 2, "QA": 0}, predecessors=[1]),
        Task(id=5,  name="Componentes Frontend", duration=5, resource_demands={"Backend": 0, "Frontend": 3, "QA": 0}, predecessors=[4]),
        Task(id=6,  name="Integración API-UI",   duration=3, resource_demands={"Backend": 1, "Frontend": 2, "QA": 0}, predecessors=[3, 5]),
        Task(id=7,  name="Testing Backend",      duration=2, resource_demands={"Backend": 1, "Frontend": 0, "QA": 2}, predecessors=[3]),
        Task(id=8,  name="Testing Frontend",     duration=2, resource_demands={"Backend": 0, "Frontend": 1, "QA": 2}, predecessors=[5]),
        Task(id=9,  name="Testing Integración",  duration=3, resource_demands={"Backend": 1, "Frontend": 1, "QA": 3}, predecessors=[6, 7, 8]),
        Task(id=10, name="Despliegue",           duration=1, resource_demands={"Backend": 1, "Frontend": 1, "QA": 0}, predecessors=[9]),
        Task(id=11, name="END",                  duration=0, resource_demands={"Backend": 0, "Frontend": 0, "QA": 0}, predecessors=[10]),
    ]

    resources = [
        Resource(name="Backend",  capacity=4),
        Resource(name="Frontend", capacity=3),
        Resource(name="QA",       capacity=3),
    ]

    # Horizonte: suma de todas las duraciones (cota superior trivial)
    time_horizon = sum(t.duration for t in tasks)

    return ProjectInstance(tasks=tasks, resources=resources, time_horizon=time_horizon)


def compute_time_windows(
    instance: ProjectInstance,
) -> Tuple[Dict[int, int], Dict[int, int]]:
    """
    Calcula ventanas de tiempo ES (Earliest Start) y LS (Latest Start)
    usando el método CPM (forward + backward pass).
    Reduce drásticamente el número de variables binarias del modelo.
    """
    tasks_by_id = {t.id: t for t in instance.tasks}
    task_ids = [t.id for t in instance.tasks]

    # --- Forward pass: Earliest Start ---
    es: Dict[int, int] = {}
    # Orden topológico simple (los IDs ya están en orden topológico)
    for tid in task_ids:
        task = tasks_by_id[tid]
        if not task.predecessors:
            es[tid] = 0
        else:
            es[tid] = max(
                es[pred] + tasks_by_id[pred].duration
                for pred in task.predecessors
            )

    # Makespan mínimo (CPM, sin restricciones de recursos)
    cpm_makespan = max(
        es[tid] + tasks_by_id[tid].duration for tid in task_ids
    )

    # Usar el mínimo entre horizonte dado y un margen sobre CPM
    effective_horizon = min(instance.time_horizon, cpm_makespan + 5)

    # --- Backward pass: Latest Start ---
    ls: Dict[int, int] = {}
    # Construir sucesores
    successors: Dict[int, List[int]] = {tid: [] for tid in task_ids}
    for task in instance.tasks:
        for pred in task.predecessors:
            successors[pred].append(task.id)

    for tid in reversed(task_ids):
        task = tasks_by_id[tid]
        if not successors[tid]:
            ls[tid] = effective_horizon - task.duration
        else:
            ls[tid] = min(
                ls[succ] - task.duration
                for succ in successors[tid]
            )
        # Asegurar que LS >= ES
        ls[tid] = max(ls[tid], es[tid])

    return es, ls
