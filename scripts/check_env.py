"""Sanity check for the Docker environment.

Prints library versions and runs one tiny quantum-kernel computation with Qiskit
(no IBM account and no network needed). Exits with a non-zero status on failure.

The extra libraries used by notebooks/notes are reported too. They never fail the check,
unless you pass --notes (make check-notes), because they are not installed when the image
is built with INSTALL_NOTES=0.
"""
import importlib
import os
import shutil
import sys

REQUIRED = [
    "numpy", "pandas", "sklearn", "matplotlib", "seaborn", "plotly",
    "jupyterlab", "qiskit", "qiskit_ibm_runtime",
]

# Installed from requirements-notes.txt (see notebooks/notes/README.md).
NOTES_MODULES = [
    "xgboost", "surprise", "keras", "tensorflow", "keras_visualizer", "pydot",
    "graphviz", "h5py", "qiskit_aer",
]
NOTES_PROGRAMS = ["dot"]  # the Graphviz executable


def check_imports() -> bool:
    ok = True
    print(f"Python {sys.version.split()[0]}")
    for name in REQUIRED:
        try:
            mod = importlib.import_module(name)
            print(f"  [ok]   {name:<20} {getattr(mod, '__version__', '?')}")
        except Exception as exc:  # noqa: BLE001
            ok = False
            print(f"  [FAIL] {name:<20} {exc}")
    return ok


def check_notes_extras() -> bool:
    """Report the libraries and programs that notebooks/notes needs. True if all are present."""
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")  # keep TensorFlow's startup chatter out of the report
    ok = True
    for name in NOTES_MODULES:
        try:
            mod = importlib.import_module(name)
            print(f"  [ok]   {name:<20} {getattr(mod, '__version__', '?')}")
        except Exception as exc:  # noqa: BLE001
            ok = False
            print(f"  [miss] {name:<20} {type(exc).__name__}: {exc}")
    for prog in NOTES_PROGRAMS:
        path = shutil.which(prog)
        ok = ok and path is not None
        print(f"  [{'ok' if path else 'miss'}]   {prog:<20} {path or 'not found on PATH'}")
    try:
        import keras  # noqa: PLC0415

        print(f"  [info] Keras backend: {keras.backend.backend()}")
    except Exception:  # noqa: BLE001
        pass
    return ok


def check_qiskit_kernel() -> bool:
    """K(x, x) must be 1 and K(x, x') must lie in [0, 1]."""
    try:
        import numpy as np
        from qiskit.circuit.library import zz_feature_map
        from qiskit.quantum_info import Statevector

        fm = zz_feature_map(feature_dimension=2, reps=2)
        a = Statevector(fm.assign_parameters([0.5, 1.2]))
        b = Statevector(fm.assign_parameters([2.0, 0.3]))
        k_same = abs(a.inner(a)) ** 2
        k_diff = abs(b.inner(a)) ** 2
        print(f"  K(x, x)  = {k_same:.6f}  (expected 1)")
        print(f"  K(x, x') = {k_diff:.6f}  (expected in [0, 1])")
        return bool(np.isclose(k_same, 1.0) and 0.0 <= k_diff <= 1.0)
    except Exception as exc:  # noqa: BLE001
        print(f"  [FAIL] Qiskit kernel: {exc!r}")
        return False


if __name__ == "__main__":
    print("== Imports ==")
    imports_ok = check_imports()
    print("== Qiskit quantum kernel (local, exact) ==")
    kernel_ok = check_qiskit_kernel()
    print("== Extras for notebooks/notes ==")
    notes_ok = check_notes_extras()
    if not notes_ok:
        print("  (missing extras: build with INSTALL_NOTES=1, i.e. plain `make build`)")
    notes_required = "--notes" in sys.argv[1:]
    if imports_ok and kernel_ok and (notes_ok or not notes_required):
        print("\nEnvironment OK")
        sys.exit(0)
    print("\nEnvironment check FAILED")
    sys.exit(1)
