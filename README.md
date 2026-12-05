# From Supervised Learning to Quantum Kernels

A hands-on, Docker-based learning path that starts from classical supervised learning
(linear regression → logistic regression → perceptron → SVM) and builds, step by step, the
concepts needed to understand **quantum kernel methods** as taught in IBM Quantum Learning
and implemented with **Qiskit**.

> **Language note:** this README is in English, while the notebooks themselves are written in
> **Spanish** (they follow a Spanish-language university course).

---

## Table of contents

- [Why this project](#why-this-project)
- [Learning path](#learning-path)
- [Quick start](#quick-start)
- [Everyday commands](#everyday-commands)
- [Project structure](#project-structure)
- [IBM Quantum credentials (optional)](#ibm-quantum-credentials-optional)
- [Configuration](#configuration)
- [Running without Docker](#running-without-docker)
- [Reproducibility and dependency versions](#reproducibility-and-dependency-versions)
- [Continuous integration](#continuous-integration)
- [Publishing to GitHub](#publishing-to-github)
- [Troubleshooting](#troubleshooting)
- [Attribution and licensing](#attribution-and-licensing)

---

## Why this project

A *quantum kernel* method is, structurally, **a classical SVM whose kernel matrix is computed
by a quantum circuit**. Everything around that matrix (data preparation, train/test split,
the classifier, evaluation) is classical machine learning. The notebooks make that statement
concrete by introducing one idea per notebook:

| Idea | Where it appears |
|---|---|
| Fit a hyperplane; the dual form only needs inner products ⟨xᵢ, xⱼ⟩ | Notebook 01 |
| Feature maps: lift data so a hyperplane can separate it | Notebook 02 |
| Train a classifier using **only** the kernel matrix K | Notebook 03 |
| SVM + `kernel="precomputed"` = the classifier IBM uses on top of a quantum K | Notebook 04 |
| The same quantum kernel computed with **Qiskit** | Notebook 05 |

## Learning path

| # | Notebook | Topics | Bridge to quantum kernels |
|---|---|---|---|
| 01 | `01_linear_regression.ipynb` | OLS, normal equation, MSE / R², 1 and 2 features, 3-D plots | Linear regression as a *linear kernel* (`K = X Xᵀ`) trained from the Gram matrix alone |
| 02 | `02_logistic_regression.ipynb` | Sigmoid, log-loss, `C`, L1/L2/ElasticNet, solvers, `predict_proba` | A linear classifier fails on concentric circles; a feature map fixes it |
| 03 | `03_perceptron.ipynb` | Perceptron rule from scratch, convergence, noise, seeds | **Kernel perceptron** that never sees `x`, only `K`; XOR solved with a polynomial kernel |
| 04 | `04_svm_and_quantum_kernels.ipynb` | Max-margin, hinge loss, `C`, support vectors, RBF, `precomputed` | A **NumPy simulation of the full IBM workflow** (ZZ feature map, shots, noise, cost in circuits) |
| 05 | `05_quantum_kernel_qiskit.ipynb` | `zz_feature_map`, `Statevector`, `StatevectorSampler`, transpilation, SVC | The same kernel with **real Qiskit**, cross-checked against the NumPy version; optional real-hardware cell |

Recommended order: **01 → 02 → 03 → 04 → 05**, alongside the IBM Quantum Learning
lesson *Quantum Kernels*.

## Quick start

**Requirements:** [Docker](https://docs.docker.com/get-docker/) with Docker Compose v2.
`make` is optional (Linux, macOS, WSL2).

```bash
# 1. Clone
git clone https://github.com/juniors90/supervised-to-quantum-kernels.git
cd supervised-to-quantum-kernels

# 2. (Optional) configure token / port
cp .env.example .env        # then edit .env

# 3. Build and start JupyterLab
make up                      # or: docker compose up -d --build
```

Open <http://localhost:8888/lab?token=quantum> (or the token you set in `.env`).
Your notebooks live in `./notebooks` on the host and are bind-mounted into the container, so
**edits persist** and show up in `git status`.

Verify the environment (library versions and a tiny Qiskit quantum-kernel computation, no IBM
account needed):

```bash
make check
```

Stop everything with `make down`.

> **Without `make`:** use `docker compose up -d --build`, `docker compose down`, and
> `docker compose run --rm lab python scripts/check_env.py`.

## Everyday commands

| Command | What it does |
|---|---|
| `make help` | List all targets |
| `make build` | Build the image |
| `make up` / `make down` | Start / stop JupyterLab |
| `make restart` | Stop and start again |
| `make logs` | Follow container logs |
| `make url` | Print the JupyterLab URL |
| `make shell` | Open a shell inside the container |
| `make check` | Check library versions + run a tiny Qiskit kernel |
| `make test-notebooks` | Execute notebooks 01–04 headless; fails on any error |
| `make freeze` | Write the exact installed versions to `requirements.lock` |
| `make clean` | Remove container, image and volumes |

To execute a single notebook headless:

```bash
docker compose run --rm lab bash -c "scripts/run_notebooks.sh notebooks/05_quantum_kernel_qiskit.ipynb"
```

## Project structure

```
.
├── notebooks/
│   ├── 01_linear_regression.ipynb
│   ├── 02_logistic_regression.ipynb
│   ├── 03_perceptron.ipynb
│   ├── 04_svm_and_quantum_kernels.ipynb
│   └── 05_quantum_kernel_qiskit.ipynb
├── scripts/
│   ├── check_env.py            # environment sanity check
│   └── run_notebooks.sh        # headless notebook execution
├── .github/workflows/ci.yml    # build + check + execute notebooks
├── Dockerfile                  # python:3.12-slim, non-root user, JupyterLab
├── docker-compose.yml          # port bound to localhost, bind mounts, env vars
├── requirements.txt
├── Makefile
├── .env.example
├── .gitignore / .dockerignore
└── LICENSE
```

## IBM Quantum credentials (optional)

Notebooks 01–05 run **entirely locally**; no IBM account is needed. A credential is only
required for the optional real-hardware cell in notebook 05 (it is disabled by default:
`RUN_ON_HARDWARE = False`).

1. Create an IBM Quantum account and generate an API key from the IBM Quantum Platform.
2. Put it in `.env` (this file is git-ignored):

   ```bash
   IBM_QUANTUM_TOKEN=your-api-key
   ```

3. Restart the container (`make restart`) and set `RUN_ON_HARDWARE = True` in notebook 05.

Prefer the environment variable over `QiskitRuntimeService.save_account(...)`: credentials saved
inside the container are lost when the container is removed.

> Channel names and available backends change between `qiskit-ibm-runtime` releases. If the
> hardware cell fails, check the current IBM documentation for the right `channel=` value.
> Running on real hardware consumes quantum time from your plan.

**Never commit your token.** `.env` is in `.gitignore`; only `.env.example` is tracked.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `JUPYTER_TOKEN` | `quantum` | JupyterLab access token. **Change it** if you share the machine |
| `JUPYTER_PORT` | `8888` | Host port mapped to JupyterLab |
| `IBM_QUANTUM_TOKEN` | *(empty)* | API key for real-hardware runs (optional) |
| `HOST_UID` / `HOST_GID` | `1000` | Container user IDs. `make` sets them from your user automatically so bind-mounted files keep your ownership on Linux |

JupyterLab is published on `127.0.0.1` only, so it is **not reachable from your network**.

## Running without Docker

```bash
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter lab
```

Python 3.10+ should work; the Docker image uses 3.12.

## Reproducibility and dependency versions

`requirements.txt` uses **lower bounds** (and caps the major version of Qiskit packages) rather
than exact pins, so you get current, compatible releases when you build. To freeze the exact
versions of a working build:

```bash
make freeze            # writes requirements.lock
```

Then commit `requirements.lock` and change the Dockerfile to
`RUN pip install -r requirements.lock` if you want fully pinned builds.

Qiskit ≥ 2.1 is required for the function form `zz_feature_map(...)` used in notebook 05.
Random seeds are fixed in all notebooks, so numeric results are reproducible for a given set of
library versions.

## Continuous integration

`.github/workflows/ci.yml` runs on every push and pull request:

1. builds the Docker image,
2. runs `scripts/check_env.py`,
3. executes notebooks 01–04 headless (a failing cell fails the build),
4. executes notebook 05 as a **non-blocking** step (`continue-on-error: true`). Remove that line
   once it is green in your repository.

## Publishing to GitHub

```bash
git init -b main
git add .
git commit -m "Initial commit: supervised learning to quantum kernels"
```

**Option A — GitHub CLI**

```bash
gh auth login
gh repo create supervised-to-quantum-kernels --public --source=. --remote=origin --push
```

**Option B — manual**

1. Create an empty repository on GitHub (no README, no license).
2. Then:

   ```bash
   git remote add origin git@github.com:juniors90/supervised-to-quantum-kernels.git
   git push -u origin main
   ```

**Tip — keep diffs clean.** Notebooks store outputs (plots, logs) inside the `.json`. The
notebooks in this repo are committed **without outputs**. To keep them that way automatically:

```bash
pip install nbstripout
nbstripout --install        # strips outputs on every commit in this repo
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `port is already allocated` | Set another `JUPYTER_PORT` in `.env`, then `make restart` |
| Permission denied writing in `notebooks/` (Linux) | Use `make up` (it passes your UID/GID). If you used plain `docker compose`, run `export HOST_UID=$(id -u) HOST_GID=$(id -g)` first, then `docker compose up -d --build` |
| `ImportError: cannot import name 'zz_feature_map'` | Your Qiskit is older than 2.1. Rebuild without cache: `docker compose build --no-cache` |
| `circuit.draw("mpl")` fails | `pylatexenc` is missing; it is in `requirements.txt`. Rebuild the image |
| A new package is not found | Add it to `requirements.txt`, then `make build && make restart` |
| Plotly figures appear blank | Hard-refresh the browser; the image already includes `nbformat` |
| Notebook 05 `K` does not match the NumPy `K` | Likely a convention difference between Qiskit versions (entanglement default or data map). See the note at the end of section 7 of the notebook |
| Windows | Use Docker Desktop with WSL2. Run commands from a WSL shell, or use plain `docker compose` instead of `make` |
| Forgot the token | `make url` prints the URL with the current token |

## Attribution and licensing

- Code and documentation original to this repository are released under the **MIT License**
  (see `LICENSE`).
- Notebooks 01–03 are rewritten and expanded from the demo notebooks of the course
  *Aprendizaje Supervisado 2024* (FAMAF, Universidad Nacional de Córdoba), which in turn adapt
  [scikit-learn gallery examples](https://scikit-learn.org/stable/auto_examples/index.html)
  (BSD-3-Clause). Notebook 04 is also based on a course demo and a scikit-learn example.
  **If you publish this repository, make sure you have the right to share the course-derived
  material, and credit the authors/instructors.**
- The quantum-kernel workflow is described in the IBM Quantum Learning lesson *Quantum
  Kernels*. This repository does not reproduce that lesson; it only follows its four-step
  structure (Qiskit patterns) and references it. Qiskit is © IBM and licensed under Apache-2.0.
- For the ZZ feature map, see Havlíček et al., *Supervised learning with quantum-enhanced
  feature spaces*, Nature 567, 209–212 (2019).
