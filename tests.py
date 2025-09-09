from functions.run_python_file import run_python_file

for i in [
    run_python_file("calculator", "main.py"), 
    run_python_file("calculator", "main.py", ["3 + 5"]),
    run_python_file("calculator", "tests.py"),
    run_python_file("calculator", "../main.py"),
    run_python_file("calculator", "nonexistent.py")
]:
    print(i)
