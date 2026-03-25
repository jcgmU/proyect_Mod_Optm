"""
Extracción de resultados del modelo resuelto a DataFrames para visualización.
"""
from __future__ import annotations

from typing import List

import pandas as pd
import pyomo.environ as pyo

from src.model.data import ProjectInstance


def extract_schedule(
    model: pyo.ConcreteModel, instance: ProjectInstance
) -> pd.DataFrame:
    """
    Extrae el cronograma de tareas del modelo resuelto.

    Returns:
        DataFrame con columnas: Task, Start, Finish, Duration, DominantResource
        (excluye tareas dummy con duración 0)
    """
    rows: List[dict] = []

    for task in instance.tasks:
        i = task.id
        if task.duration == 0:
            continue  # Omitir START y END

        # Encontrar el periodo de inicio (donde x[i,t] == 1)
        start_time = 0
        for t in range(int(pyo.value(model.ES[i])), int(pyo.value(model.LS[i])) + 1):
            if pyo.value(model.x[i, t]) > 0.5:
                start_time = t
                break

        # Recurso dominante: el que más demanda tiene
        dominant = max(
            task.resource_demands,
            key=lambda k: task.resource_demands[k],
        )
        # Si todos son 0, asignar "General"
        if task.resource_demands[dominant] == 0:
            dominant = "General"

        rows.append({
            "Task": task.name,
            "TaskID": task.id,
            "Start": start_time,
            "Finish": start_time + task.duration,
            "Duration": task.duration,
            "DominantResource": dominant,
        })

    df = pd.DataFrame(rows)
    df = df.sort_values("Start").reset_index(drop=True)
    return df


def extract_resource_profile(
    model: pyo.ConcreteModel, instance: ProjectInstance
) -> pd.DataFrame:
    """
    Calcula el perfil de uso de recursos por periodo.

    Returns:
        DataFrame con columnas: Period, Resource, Usage, Capacity
    """
    # Primero extraer los tiempos de inicio
    start_times = {}
    for task in instance.tasks:
        i = task.id
        if task.duration == 0:
            continue
        for t in range(int(pyo.value(model.ES[i])), int(pyo.value(model.LS[i])) + 1):
            if pyo.value(model.x[i, t]) > 0.5:
                start_times[i] = t
                break

    makespan = get_makespan(model)
    capacity_map = {r.name: r.capacity for r in instance.resources}

    rows: List[dict] = []
    for t in range(makespan):
        for resource in instance.resources:
            usage = 0
            for task in instance.tasks:
                if task.duration == 0:
                    continue
                s = start_times.get(task.id)
                if s is not None and s <= t < s + task.duration:
                    usage += task.resource_demands.get(resource.name, 0)

            rows.append({
                "Period": t,
                "Resource": resource.name,
                "Usage": usage,
                "Capacity": resource.capacity,
            })

    return pd.DataFrame(rows)


def get_makespan(model: pyo.ConcreteModel) -> int:
    """Retorna el valor del makespan (Cmax) del modelo resuelto."""
    return int(round(pyo.value(model.Cmax)))
