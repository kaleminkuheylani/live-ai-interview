import modal
import subprocess
import os
import tempfile
import shutil

# ─────────────────────────────────────────────
# Image
# ─────────────────────────────────────────────
image = modal.Image.debian_slim().pip_install(
    "pandas",
    "scikit-learn",
    "xgboost",
    "lightgbm",
    "shap",
    "mlflow",
    "tensorflow",
    "pytest",
    "pytest-json-report",
    "matplotlib",
    "numpy"
)

app = modal.App("datasciencetutor-runner")

# ─────────────────────────────────────────────
# API
# ─────────────────────────────────────────────
@app.function(
    image=image,
    secrets=[modal.Secret.from_name("create-my-credentials")]
)
@modal.fastapi_endpoint(method="POST")
def execute_code(request: dict):

    username = os.getenv("username")
    password = os.getenv("password")

    code = request.get("code", "")
    test_script = request.get("test_script", "")

    # ─────────────────────────────────────────────
    # Isolated workspace (CRITICAL)
    # ─────────────────────────────────────────────
    workspace = tempfile.mkdtemp(prefix="ds_runner_")

    solution_path = os.path.join(workspace, "solution.py")
    test_path = os.path.join(workspace, "test_code.py")

    try:
        # ─────────────────────────────────────────────
        # Write solution (FIXED NAME)
        # ─────────────────────────────────────────────
        with open(solution_path, "w") as f:
            f.write(code)

        # ─────────────────────────────────────────────
        # Build test file
        # ─────────────────────────────────────────────
        if test_script:

            full_test = (
                "import sys\n"
                f"sys.path.insert(0, '{workspace}')\n"
                "import solution\n\n"
                + test_script
            )

            with open(test_path, "w") as f:
                f.write(full_test)

            # ─────────────────────────────────────────────
            # CRITICAL FIX: PYTHONPATH
            # ─────────────────────────────────────────────
            env = os.environ.copy()
            env["PYTHONPATH"] = workspace

            result = subprocess.run(
                [
                    "pytest",
                    test_path,
                    "-q",
                    "--disable-warnings"
                ],
                capture_output=True,
                text=True,
                timeout=60,
                env=env
            )

        else:
            result = subprocess.run(
                ["python", solution_path],
                capture_output=True,
                text=True,
                timeout=30
            )

        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "exit_code": result.returncode,
        }

    except subprocess.TimeoutExpired:
        return {
            "stdout": "",
            "stderr": "Execution timed out.",
            "exit_code": -1,
        }

    except Exception as e:
        return {
            "stdout": "",
            "stderr": str(e),
            "exit_code": -2,
        }

    finally:
        # cleanup
        shutil.rmtree(workspace, ignore_errors=True)