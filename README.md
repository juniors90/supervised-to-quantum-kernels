# From Supervised Learning to Quantum Kernels

A hands-on, Docker-based learning path that starts from classical supervised learning
(linear regression → logistic regression → perceptron → SVM) and builds, step by step, the
concepts needed to understand **quantum kernel methods** as taught in IBM Quantum Learning
and implemented with **Qiskit**.

> **Language note:** this README is in English, while notebooks 01-05 are written in
> **Spanish** (they follow a Spanish-language university course). The course demos in
> `notebooks/notes/` are in English.

---

## Table of contents

- [Why this project](#why-this-project)
- [Learning path](#learning-path)
- [Course demo notebooks (notes)](#course-demo-notebooks-notes)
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

## Course demo notebooks (notes)

`notebooks/notes/` holds the twelve demo notebooks of the course *Aprendizaje Supervisado 2024*,
translated to English and documented. The (Spanish) study notes explain each one in its own
subsection; [`notebooks/notes/README.md`](notebooks/notes/README.md) says which. They are independent
from notebooks 01-05 and have their own commands, so they never affect `make test-notebooks` or the
core CI job.

| Demo | Notebook | Needs besides the core packages |
|---|---|---|
| 1 | `demo_1_linear_regression.ipynb` | - |
| 2 | `demo_2_logistic_regression.ipynb` | - |
| 3 | `demo_3_perceptron.ipynb` | `mlutils.py` |
| 4 | `demo_4_svm.ipynb` | `mlutils.py` |
| 5 | `demo_5_kernels.ipynb` | Qiskit Aer |
| 6 | `demo_6_neural_networks.ipynb` | TensorFlow/Keras, Graphviz, `demo_6_dataset/` |
| 7 | `demo_7_naive_bayes.ipynb` | `demo_7_dataset/spam_or_ham.txt` |
| 8 | `demo_8_trees.ipynb` | Graphviz; downloads California housing |
| 9 | `demo_9_random_forest.ipynb` | Graphviz; one cell shows `images/confusion_matrix.png` (optional) |
| 10 | `demo_10_boosting.ipynb` | XGBoost, Graphviz; downloads California housing |
| 11 | `demo_11_Recommender_systems.ipynb` | Surprise, `demo_11_dataset/` (Book-Crossing) |
| 12 | `demo_12_ML_practices.ipynb` | XGBoost, `demo_12_dataset/` (Kaggle Titanic) |

The extra libraries are installed by the default image (see `requirements-notes.txt`). The original
course notebooks and their datasets live in `notebooks/notes/course/`: the tests look for data there
and never execute the originals. A note whose data or libraries are missing is **skipped**, not
failed. `make up` links the datasets next to the notes (`make link-data` does only that), so the notes
also work when opened in JupyterLab.

```bash
make link-data                   # link notes/course/demo_*_dataset next to the notes (make up already does it)
make list-notes                  # which notes are ready and what is missing
make test-notes                  # execute every note that can run
make test-note NOTE=demo_12      # execute one
make check-notes                 # verify the extra libraries
```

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

> The default image also includes the extras for [`notebooks/notes`](notebooks/notes/README.md)
> (TensorFlow, Surprise, XGBoost, Graphviz...), so the first build takes longer. If you only need
> notebooks 01–05, use `make build-lite` (or set `INSTALL_NOTES=0` in `.env`).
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
| `make build-lite` | Build the image without the extras used by `notebooks/notes` (smaller, faster) |
| `make check-notes` | Check the extra libraries used by `notebooks/notes` |
| `make list-notes` | List the notes and what each one is missing |
| `make link-data` | Link the datasets in `notebooks/notes/course/` next to the notes, so JupyterLab finds them (symbolic links, nothing copied); `make up` runs it for you |
| `make test-notes` | Execute `notebooks/notes` headless; skips notebooks whose data is missing (`ARGS=--strict` to fail on skips) |
| `make test-note NOTE=demo_12` | Execute one note |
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
│   ├── 05_quantum_kernel_qiskit.ipynb
│   └── notes/                  # the 12 course demos (English); see notes/README.md
│       ├── demo_1_linear_regression.ipynb ... demo_12_ML_practices.ipynb
│       ├── mlutils.py          # course helper module used by demos 3, 4 and 6
│       ├── notes_manifest.json # what each demo needs (data, libraries); read by run_notes.py
│       ├── images/             # outputs of demo 6; optional input of demo 9
│       └── course/             # original course notebooks + datasets (not executed by the tests)
├── scripts/
│   ├── check_env.py            # environment sanity check (--notes: also the extras)
│   ├── link_course_data.sh     # make link-data: link notes/course/demo_*_dataset into notes/
│   ├── run_notebooks.sh        # headless notebook execution
│   └── run_notes.py            # headless execution of notebooks/notes (PASS / FAIL / SKIP)
├── .github/workflows/ci.yml    # core job + notes job
├── Dockerfile                  # python:3.12-slim, non-root user, JupyterLab
├── docker-compose.yml          # port bound to localhost, bind mounts, env vars
├── requirements.txt
├── requirements-notes.txt      # extras for notebooks/notes (TensorFlow, Surprise, XGBoost...)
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
| `INSTALL_NOTES` | `1` | `1` installs the extras used by `notebooks/notes` (TensorFlow, Surprise, XGBoost, Qiskit Aer, Graphviz). `0` builds the smaller core image (same as `make build-lite`) |
| `HOST_UID` / `HOST_GID` | `1000` | Container user IDs. `make` sets them from your user automatically so bind-mounted files keep your ownership on Linux |

JupyterLab is published on `127.0.0.1` only, so it is **not reachable from your network**.

## Running without Docker

```bash
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter lab
```

For `notebooks/notes` also run `pip install -r requirements-notes.txt` and install Graphviz
(`sudo apt install graphviz`, or `brew install graphviz`). Then `python scripts/run_notes.py --list`
works the same way as `make list-notes`.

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

`requirements-notes.txt` follows the same policy, and `make freeze` records everything installed in
the image, extras included.

Qiskit ≥ 2.1 is required for the function form `zz_feature_map(...)` used in notebook 05.
Random seeds are fixed in all notebooks, so numeric results are reproducible for a given set of
library versions.

## Continuous integration

`.github/workflows/ci.yml` runs on every push and pull request:

Job `docker` (core, built with `INSTALL_NOTES=0` so it stays fast):

1. builds the Docker image,
2. runs `scripts/check_env.py`,
3. executes notebooks 01–04 headless (a failing cell fails the build),
4. executes notebook 05 as a **non-blocking** step (`continue-on-error: true`). Remove that line
   once it is green in your repository.

Job `notes` (full image, **non-blocking** while you bring the notes in):

1. builds the Docker image with the extras,
2. runs `scripts/check_env.py --notes`,
3. executes `notebooks/notes` with `scripts/run_notes.py` (data is looked up in `notes/` and
   `notes/course/`; `notes/course/*.ipynb` is not executed). Notebooks whose data is not in the
   repository are skipped. Remove `continue-on-error` from the job once it is green.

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
notebooks in this repo are committed **without outputs** (the ones in `notebooks/notes` come with
their outputs; after `nbstripout --install` they are stripped at your next commit). To keep them that way
automatically:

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
| `make test-notes` skips a notebook | Its data is not there yet. `make list-notes` shows the missing files; each goes in `notebooks/notes/course/` (or `notebooks/notes/`, see its README) |
| A note cannot find `demo_12_dataset/...` in JupyterLab | JupyterLab runs a notebook with its own folder as the working directory. `make up` links the datasets in `notes/course/` into `notes/`; if you started with plain `docker compose`, run `make link-data` |
| `ModuleNotFoundError: tensorflow` / `ExecutableNotFound: dot` in a note | The image was built with `INSTALL_NOTES=0`. Run `make build` (or `make up`) without it |
| Building is slow or the image is large | TensorFlow dominates. Use `make build-lite` if you do not need `notebooks/notes` |
| JupyterLab asks which kernel to use | Choose *Python 3 (ipykernel)* |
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
- The notebooks in `notebooks/notes` are English translations of the course demos, documented and
  extended. `mlutils.py` is the course's helper module. The datasets in `notebooks/notes/course/`
  (Book-Crossing, the Kaggle Titanic files, ...) keep their own terms, and `demo_11_dataset` is large:
  check that you may share them before publishing, or add the folder to `.gitignore`.
- The quantum-kernel workflow is described in the IBM Quantum Learning lesson *Quantum
  Kernels*. This repository does not reproduce that lesson; it only follows its four-step
  structure (Qiskit patterns) and references it. Qiskit is © IBM and licensed under Apache-2.0.
- For the ZZ feature map, see Havlíček et al., *Supervised learning with quantum-enhanced
  feature spaces*, Nature 567, 209–212 (2019).
