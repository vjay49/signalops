import os
import socket
import subprocess
from datetime import datetime, timezone
from typing import Any, Dict, Optional

import mlflow


def _get_git_sha() -> Optional[str]:
    try:
        sha = subprocess.check_output(["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL)
        return sha.decode("utf-8").strip()
    except Exception:
        return None


def init_mlflow(
    exp_name: str,
    *,
    tracking_uri: Optional[str] = None,
    run_name: Optional[str] = None,
    tags: Optional[Dict[str, Any]] = None,
    enable_autolog_sklearn: bool = False,
    enable_autolog_pytorch: bool = False,
    fail_if_no_tracking: bool = False,
) -> str:
    """
    Initialize MLflow tracking + experiment, with helpful defaults and metadata.

    Returns:
        tracking_uri_used (str)
    """
    uri = tracking_uri or os.getenv("MLFLOW_TRACKING_URI") or "http://localhost:5000"

    # Set tracking
    mlflow.set_tracking_uri(uri)

    # Ensure experiment exists
    mlflow.set_experiment(exp_name)

    if enable_autolog_sklearn:
        try:
            import mlflow.sklearn

            mlflow.sklearn.autolog(log_models=True)
        except Exception as e:
            if fail_if_no_tracking:
                raise
            print(f"[mlflow] sklearn autolog not enabled: {e}")

    if enable_autolog_pytorch:
        try:
            import mlflow.pytorch

            mlflow.pytorch.autolog(log_models=True)
        except Exception as e:
            if fail_if_no_tracking:
                raise
            print(f"[mlflow] pytorch autolog not enabled: {e}")

    # Start a run only if caller wants a run_name/tags
    if run_name or tags:
        base_tags: Dict[str, Any] = {
            "project": os.getenv("PROJECT_NAME", "signalops"),
            "env": os.getenv("ENV", "local"),
            "host": socket.gethostname(),
            "user": os.getenv("USER") or os.getenv("USERNAME") or "unknown",
            "git_sha": _get_git_sha() or "unknown",
            "started_utc": datetime.now(timezone.utc).isoformat(),
        }
        if os.getenv("DOCKER_CONTAINER", "").lower() in {"1", "true", "yes"}:
            base_tags["runtime"] = "docker"

        if tags:
            base_tags.update(tags)

        mlflow.start_run(run_name=run_name)
        mlflow.set_tags(base_tags)

        # Log some env vars that matter for reproducibility
        mlflow.log_params(
            {
                "python_version": f"{os.sys.version_info.major}.{os.sys.version_info.minor}.{os.sys.version_info.micro}",
                "tracking_uri": uri,
            }
        )

    return uri
