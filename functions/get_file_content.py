from os import path
import config
def get_file_content(working_directory, file_path):
    full_path = path.join(working_directory, file_path)
    if not path.abspath(full_path).startswith(path.abspath(working_directory)):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not path.isfile(full_path):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    try:
        with open(path.abspath(full_path), "r") as f:
            file_content_string = f.read(config.MAX_CHARS)
            if path.getsize(full_path) > 10000:
                return f'{file_content_string} [...File "{file_path}" truncated at 10000 characters]'
            return file_content_string
    except Exception as e:
        print(f"Error encountered: {e}")

