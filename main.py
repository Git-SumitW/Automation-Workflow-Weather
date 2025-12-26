import yaml
import sys
import urllib.request
import json
import time


def load_workflow(path):
    try:
        with open(path, "r") as f:
            data = yaml.safe_load(f)
    except FileNotFoundError:
        raise RuntimeError(f"Workflow file not found: {path}")
    except yaml.YAMLError as e:
        raise RuntimeError(f"Invalid YAML: {e}")

    if not data or "steps" not in data:
        raise ValueError("workflow.yaml is empty or missing 'steps'")

    if not isinstance(data["steps"], list):
        raise ValueError("'steps' must be a list")

    return data["steps"]


def execute_step(step, index):
    step_type = step.get("type")
    if not step_type:
        raise ValueError(f"Step {index} missing 'type'")

    if step_type == "print":
        print(step.get("message", ""))

    elif step_type == "weather":
        lat = step.get("latitude")
        lon = step.get("longitude")

        if lat is None or lon is None:
            raise ValueError(f"Step {index} missing latitude/longitude")

        url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}&current_weather=true"
        )

        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())

        weather = data.get("current_weather")
        if not weather:
            raise RuntimeError("Weather data missing")

        print(
            f"Temperature: {weather['temperature']}°C | "
            f"Wind: {weather['windspeed']} km/h"
        )

    else:
        raise ValueError(f"Unknown step type '{step_type}'")


def run_workflow(steps):
    for i, step in enumerate(steps, start=1):
        execute_step(step, i)


def main():
    watch_mode = "--watch" in sys.argv
    workflow_path = "workflow.yaml"

    steps = load_workflow(workflow_path)

    if watch_mode:
        print("Hourly weather watch started (Ctrl+C to stop)")
        while True:
            run_workflow(steps)
            print("Sleeping for 1 hour...\n")
            time.sleep(3600)
    else:
        run_workflow(steps)


if __name__ == "__main__":
    main()
