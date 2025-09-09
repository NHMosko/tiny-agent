from os import path

def write_file(working_directory, file_path, content):
    full_path = path.join(working_directory, file_path)
    if not path.abspath(full_path).startswith(path.abspath(working_directory)):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    
    try:
        with open(full_path, "w") as f:
            if f.write(content) == len(content):
                return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        print(f"Error encountered: {e}")

    
