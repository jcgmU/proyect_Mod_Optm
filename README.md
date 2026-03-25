# RCPSP Optimizer

**Planificación óptima de proyectos con restricciones de recursos mediante Programación Lineal Entera Mixta.**

Aplicación web interactiva desarrollada con Streamlit que resuelve el *Resource-Constrained Project Scheduling Problem* (RCPSP) utilizando un modelo MILP construido sobre Pyomo. Diseñada como producto final para la asignatura de Modelamiento y Optimización.

---

## Descripción del Problema

El RCPSP es un problema clásico de investigación de operaciones que busca determinar el instante de inicio de cada actividad de un proyecto de tal manera que:

- Se respeten las relaciones de **precedencia** entre tareas.
- No se supere la **capacidad máxima** de cada recurso renovable en ningún periodo.
- Se **minimice la duración total** del proyecto (makespan).

Su complejidad es NP-hard, lo que hace necesario el uso de solvers de programación entera para instancias de tamaño real.

---

## Formulación Matemática

El modelo implementado es la formulación *time-indexed* estándar.

**Conjuntos**

| Símbolo | Descripción |
|---------|-------------|
| `I` | Conjunto de actividades |
| `T` | Periodos de tiempo discretos `{0, 1, ..., T_max}` |
| `K` | Recursos renovables (Backend, Frontend, QA) |
| `A` | Arcos de precedencia `(i, j)` |

**Parámetros**

| Símbolo | Descripción |
|---------|-------------|
| `d_i` | Duración de la actividad `i` |
| `r_{i,k}` | Demanda del recurso `k` por la actividad `i` |
| `R_k` | Capacidad máxima del recurso `k` |
| `ES_i`, `LS_i` | Ventanas de tiempo (CPM forward/backward pass) |

**Variables de decisión**

```
x[i,t] ∈ {0, 1}   →  1 si la actividad i inicia en el periodo t
Cmax   ∈ Z+        →  makespan del proyecto
```

**Función objetivo**

```
min  Cmax
```

**Restricciones**

```
(C1) Unicidad de inicio:
     sum{ x[i,t] : t ∈ [ES_i, LS_i] } = 1   ∀ i ∈ I

(C2) Precedencia:
     sum{ t · x[i,t] } + d_i  ≤  sum{ t · x[j,t] }   ∀ (i,j) ∈ A

(C3) Capacidad de recursos:
     sum{ r[i,k] · x[i,s] : s ∈ [max(ES_i, t-d_i+1), min(LS_i, t)] }  ≤  R_k
                                                          ∀ k ∈ K, t ∈ T

(C4) Definición del makespan:
     sum{ t · x[i,t] } + d_i  ≤  Cmax   ∀ i ∈ I
```

Las ventanas `[ES_i, LS_i]` se calculan mediante un preprocesamiento CPM antes de construir el modelo, lo que reduce el número de variables binarias activas en aproximadamente un 65%.

---

## Arquitectura del Proyecto

La aplicación está diseñada con separación estricta de capas. La capa de optimización no tiene dependencias hacia la capa de interfaz.

```
Mod_Opt/
├── app.py                      # Punto de entrada y orquestador principal
├── requirements.txt            # Dependencias Python
├── packages.txt                # Paquetes del sistema (para Streamlit Cloud)
│
├── .streamlit/
│   └── config.toml             # Tema dark y configuración del servidor
│
├── static/
│   └── hero_bg.jpg             # Imagen de fondo del hero (comprimida)
│
└── src/
    ├── model/
    │   ├── data.py             # Dataclasses: Task, Resource, ProjectInstance
    │   ├── solver.py           # Formulación MILP con Pyomo + dispatch del solver
    │   └── results.py          # Extracción de resultados hacia DataFrames
    │
    ├── viz/
    │   ├── gantt.py            # Diagrama de Gantt (Plotly timeline)
    │   └── resources.py        # Perfil de utilización de recursos (Plotly subplots)
    │
    └── ui/
        ├── css.py              # Inyección de CSS — tema "Dark Tech"
        ├── hero.py             # Sección hero con imagen de fondo y overlay
        ├── sidebar.py          # Panel de control con tooltips descriptivos
        ├── dashboard.py        # KPIs, Gantt y gráfico de recursos
        └── skills.py           # Sección de habilidades del desarrollador
```

**Flujo de datos**

```
Sidebar (inputs)
    └─> ProjectInstance
            └─> build_rcpsp_model()  →  ConcreteModel (Pyomo)
                    └─> solve_model()  →  (model, status, elapsed)
                            ├─> extract_schedule()        →  DataFrame
                            ├─> extract_resource_profile() →  DataFrame
                            └─> get_makespan()             →  int
                                    └─> dashboard.render()  →  Plotly charts
```

---

## Tecnologías

| Capa | Tecnología | Versión mínima |
|------|-----------|----------------|
| Interfaz | Streamlit | 1.40 |
| Optimización | Pyomo | 6.7 |
| Visualización | Plotly | 5.22 |
| Manipulación de datos | Pandas | 2.2 |
| Solver (primario) | GLPK | 5.0 |
| Solver (alternativo) | CBC (COIN-OR) | 2.10 |

---

## Instalación Local

### Requisitos previos

- Python 3.10 o superior
- Homebrew (macOS) o gestor de paquetes equivalente

### Pasos

**1. Clonar el repositorio**

```bash
git clone https://github.com/jcgmU/proyect_Mod_Optm.git
cd proyect_Mod_Optm
```

**2. Crear y activar el entorno virtual**

```bash
python3 -m venv .venv
source .venv/bin/activate      # macOS / Linux
.venv\Scripts\activate         # Windows
```

**3. Instalar dependencias Python**

```bash
pip install -r requirements.txt
```

**4. Instalar los solvers**

```bash
# GLPK (recomendado, más rápido para esta instancia)
brew install glpk

# CBC (opcional, recomendado para instancias grandes)
brew install cbc
```

En sistemas Linux (Ubuntu/Debian):

```bash
sudo apt-get install glpk-utils coinor-cbc
```

**5. Ejecutar la aplicación**

```bash
streamlit run app.py
```

La aplicación estará disponible en `http://localhost:8501`.

---

## Uso

1. Ajustar la **capacidad de cada recurso** (Backend, Frontend, QA) mediante los sliders del panel lateral. Cada slider tiene un tooltip que describe el rol del equipo.
2. Seleccionar el **motor de optimización**: GLPK o CBC. Un panel expandible explica las diferencias entre ambos.
3. Definir el **tiempo límite** en segundos para el solver.
4. Presionar **Optimizar Cronograma**.
5. Revisar los resultados:
   - **KPIs**: makespan total, tiempo de resolución y número de tareas.
   - **Diagrama de Gantt**: cronograma completo coloreado por recurso dominante.
   - **Perfil de recursos**: uso por periodo vs. capacidad máxima (línea roja).
   - **Tabla de detalle**: inicio, fin y duración de cada actividad.

Si se selecciona CBC y no está instalado, la aplicación realiza un **fallback automático** a GLPK y muestra un aviso sin interrumpir la ejecución.

---

## Instancia de Ejemplo

El modelo incluye una instancia de desarrollo de software con 10 actividades reales y dos nodos dummy (START/END):

| ID | Actividad | Duración | Backend | Frontend | QA | Predecesores |
|----|-----------|:--------:|:-------:|:--------:|:--:|:------------:|
| 1 | Diseño Arquitectura | 3 | 2 | 0 | 0 | — |
| 2 | Diseño BD | 2 | 1 | 0 | 0 | 1 |
| 3 | Desarrollo API | 4 | 3 | 0 | 0 | 2 |
| 4 | Wireframes UI/UX | 2 | 0 | 2 | 0 | 1 |
| 5 | Componentes Frontend | 5 | 0 | 3 | 0 | 4 |
| 6 | Integración API-UI | 3 | 1 | 2 | 0 | 3, 5 |
| 7 | Testing Backend | 2 | 1 | 0 | 2 | 3 |
| 8 | Testing Frontend | 2 | 0 | 1 | 2 | 5 |
| 9 | Testing Integración | 3 | 1 | 1 | 3 | 6, 7, 8 |
| 10 | Despliegue | 1 | 1 | 1 | 0 | 9 |

Capacidades por defecto: Backend = 4, Frontend = 3, QA = 3.
Solución óptima verificada: **makespan = 17 días** (GLPK: ~0.6 s, CBC: ~3.3 s).

---

## Deploy en Streamlit Cloud

El repositorio incluye `packages.txt` con las dependencias del sistema necesarias. Streamlit Cloud instala los solvers automáticamente durante el build.

1. Ir a [share.streamlit.io](https://share.streamlit.io)
2. Conectar el repositorio `jcgmU/proyect_Mod_Optm`
3. Rama: `main` — Archivo principal: `app.py`
4. Hacer clic en **Deploy**

No se requiere ninguna configuración adicional de secretos ni variables de entorno.

---

## Estructura del Modelo Pyomo

```python
# Conjuntos
model.I    = pyo.Set(...)             # Actividades
model.T    = pyo.RangeSet(0, T_max)  # Periodos
model.K    = pyo.Set(...)             # Recursos
model.Arcs = pyo.Set(dimen=2)        # Arcos de precedencia

# Variables
model.x    = pyo.Var(model.I, model.T, within=pyo.Binary)
model.Cmax = pyo.Var(within=pyo.NonNegativeIntegers)

# Objetivo
model.obj  = pyo.Objective(rule=lambda m: m.Cmax, sense=pyo.minimize)

# Restricciones
model.start_once    # C1: unicidad
model.precedence    # C2: precedencia
model.resource_cap  # C3: capacidad
model.makespan_def  # C4: makespan
```

---

## Licencia

Proyecto académico — Asignatura de Modelamiento y Optimización, 2026.
