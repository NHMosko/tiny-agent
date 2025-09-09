from os import path
import subprocess

def run_python_file(working_directory, file_path, args=[]):
    full_path = path.join(working_directory, file_path)
    if not path.abspath(full_path).startswith(path.abspath(working_directory)):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not path.exists(full_path):
        return f'Error: File "{file_path}" not found'
    if not full_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    
    try:
        commands = ["python", file_path]
        if args:
            commands.extend(args)
        completed_process = subprocess.run(commands, capture_output=True, text=True, timeout=30, cwd=working_directory)
        
        out = f"STDOUT:\n{completed_process.stdout}\nSTDERR:\n{completed_process.stderr}"
        if not completed_process.stdout and not completed_process.stderr:
            return "No output produced."
        if completed_process.returncode != 0:
            out += f"Process exited with code {completed_process.returncode}"
        return out
    except Exception as e:
        return f"Error: executing python file: {e}"