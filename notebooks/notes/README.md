# Course demo notebooks (`notebooks/notes`)

The twelve demo notebooks of the course *Aprendizaje Supervisado 2024* (Diplomatura en Ciencia de
Datos, FAMAF-UNC), translated to English and documented. The Spanish study notes (*Apunte de
Aprendizaje Supervisado*, Classes I to IV) explain each one in a subsection of its own, with the
controls behind the numbers quoted there; the last column below gives the subsection number in
version 13 of the notes.

They are independent from notebooks `01`-`05` in the parent folder. They have their own test command
and their own CI job, so adding or breaking a note never affects the core project.

## Layout

```
notebooks/notes/
├── demo_1_linear_regression.ipynb ... demo_12_ML_practices.ipynb   # the notes (English): what is tested
├── mlutils.py                  # course helper module used by demos 3, 4 and 6
├── notes_manifest.json         # what each note needs; read by scripts/run_notes.py
├── images/                     # demo 6 writes its pictures here; demo 9 reads one from here
└── course/                     # the original course material: Spanish notebooks and their datasets
    ├── demo_*.ipynb            #   never executed by the tests
    └── demo_*_dataset/         #   the data that the notes use
```

| Demo | Notebook | Topic | Study notes (v13) |
|---|---|---|---|
| 1 | `demo_1_linear_regression.ipynb` | Linear regression in practice | 6.4 |
| 2 | `demo_2_logistic_regression.ipynb` | Logistic regression in practice | 8.4 |
| 3 | `demo_3_perceptron.ipynb` | The perceptron | 9.2 |
| 4 | `demo_4_svm.ipynb` | Linear SVM | 10.7 |
| 5 | `demo_5_kernels.ipynb` | Kernels and quantum kernels with Qiskit | 12.7 |
| 6 | `demo_6_neural_networks.ipynb` | Neural networks with scikit-learn and Keras | 13.14 |
| 7 | `demo_7_naive_bayes.ipynb` | Multinomial Naive Bayes for spam | 14.9 |
| 8 | `demo_8_trees.ipynb` | Decision trees | 16.7 |
| 9 | `demo_9_random_forest.ipynb` | Random forests | 18.4 |
| 10 | `demo_10_boosting.ipynb` | XGBoost | 19.7 |
| 11 | `demo_11_Recommender_systems.ipynb` | Recommender systems with Surprise | 23.6 |
| 12 | `demo_12_ML_practices.ipynb` | ML practices on the Titanic data | 25.3 |

The notebooks are saved **with their outputs**, so you can read them on GitHub without running
anything. If you ran `nbstripout --install` in this repository, the outputs are stripped when you
commit; the notebooks stay reproducible either way.

## Run them

```bash
make up                          # links the datasets (first time) and starts JupyterLab; open notebooks/notes/
make list-notes                  # which notes are ready, and what the others are missing
make test-notes                  # execute every note that can run, headless
make test-note NOTE=demo_12      # execute one
make check-notes                 # verify the extra libraries
```

`make test-notes` runs each notebook in a **temporary copy**, so the files they write
(demo 6 saves its pictures in `images/`) never end up in your working tree. Executed copies are saved in
`/tmp/executed/notes` inside the container. A notebook whose data or libraries are missing is
reported as `SKIP`; use `make test-notes ARGS=--strict` to make skips fail, and
`make test-notes ARGS=--offline` to skip the notebooks that download data. The notebooks in
`course/` are not executed.

## Data

The notes read their data with relative paths such as `demo_12_dataset/train.csv`. In JupyterLab the
working directory is the folder of the notebook, so those folders have to be visible in
`notebooks/notes/`, while the course keeps them in `notebooks/notes/course/`. Two ways to get both:

* **`make test-notes`** needs nothing: `run_notes.py` looks for data in `notes/` and then in
  `notes/course/` (`data_search_path` in the manifest) and puts what it finds next to each notebook
  in its temporary copy.
* **JupyterLab**: `make up` does it for you (or run `make link-data` on its own). It creates relative symbolic links
  (`demo_12_dataset -> course/demo_12_dataset`, ...) so nothing is copied. Git stores a link as a few
  bytes, so you can commit them. If your system cannot use symbolic links, copy the folders instead.

What each note reads:

| Folder / file | Used by | Notes |
|---|---|---|
| `mlutils.py` | demos 3, 4, 6 | course helper module; a real file in `notes/` |
| `demo_6_dataset/train_catvnoncat.h5`, `demo_6_dataset/test_catvnoncat.h5` | demo 6 | |
| `demo_7_dataset/spam_or_ham.txt` | demo 7 | |
| `demo_11_dataset/BX-Users.csv`, `demo_11_dataset/BX-Book-Ratings.csv` | demo 11 | Book-Crossing: semicolon separated, `latin-1` |
| `demo_12_dataset/train.csv`, `demo_12_dataset/test.csv` | demo 12 | Kaggle, *Titanic: Machine Learning from Disaster* |
| `images/confusion_matrix.png` | demo 9 (optional) | a picture from the course that one cell displays; see below |

Two demos also download data the first time they run: demos 8 and 10 fetch California housing
through scikit-learn, and demo 6 fetches MNIST through Keras. They need internet access once; the
downloads land in the container's home folder and are lost when the container is removed.

**Demo 9 and the missing picture.** One cell of demo 9 displays `images/confusion_matrix.png`, a
static picture that was not part of the notebook. Without it that cell shows a `FileNotFoundError`
and the rest of the notebook runs normally. The manifest lists this error as *expected*
(`expected_errors`), so the test passes with or without the picture; any other error still fails it.
If you have the picture, put it in `notes/images/` (or `notes/course/images/` and run
`make link-data`).

**Big datasets and Docker.** `COPY notebooks/ notebooks/` in the Dockerfile copies everything under
`notebooks/` into the image, datasets included, although the bind mount provides them at run time
anyway. Add the large ones to `.dockerignore` to keep the build context small:

```
notebooks/notes/course/demo_11_dataset/
```

## Add or update a notebook

1. Put the notebook in this folder (not in `course/`).
2. Add an entry to `notes_manifest.json` if it needs data, libraries or programs. Notebooks that are
   not listed there run with no prerequisites. The keys are:
   - `requires`: files or folders that must exist in `notes/` or `notes/course/`;
   - `modules`: Python modules that must be importable;
   - `programs`: executables that must be on `PATH` (for example `dot`);
   - `timeout`: seconds allowed (default 3600);
   - `network`: `true` if it downloads data when it runs;
   - `expected_errors`: known errors that are accepted, as `{"cell_contains": "...", "ename": "..."}`;
   - `note`: free text shown by `make list-notes`.
3. Add any new pip package to `requirements-notes.txt`, then `make build && make restart`.
4. `make test-note NOTE=<part of the file name>`.

Notebooks should use relative paths (`demo_12_dataset/train.csv`): they run with this folder as the
working directory, both in JupyterLab and in the tests. Use the `Python 3 (ipykernel)` kernel; the
test runner forces `python3` anyway, but a custom kernel name makes JupyterLab ask which kernel to use.

## What the extras are for

| Package / program | Used by |
|---|---|
| `xgboost` | demos 10, 12 |
| `scikit-surprise` | demo 11 |
| `keras`, `tensorflow-cpu` (`tensorflow` on arm64), `keras-visualizer`, `pydot` | demo 6 |
| `graphviz` (pip) and the `dot` program (apt) | demos 6, 8, 9, 10 |
| `h5py` | `mlutils.py` (demos 3, 4, 6) |
| `qiskit-aer` | demo 5 |

They live in `requirements-notes.txt` and are installed when the image is built with
`INSTALL_NOTES=1` (the default). `make build-lite` builds without them, which is faster; the notes
that need them are then skipped.

## Reproducibility

The outputs saved in these notebooks were produced with Python 3.13 and recent library releases (for
example scikit-learn 1.9), while the Docker image installs the newest releases that satisfy the
requirements files, so small numeric differences are possible. The `MLPClassifier` in demo 12 is not
seeded in the course's original code, so its numbers also change in the second decimal from run to
run; the notebook and the study notes say so where it matters.
