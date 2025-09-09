import os

def get_files_info(working_directory, directory="."):
    full_directory = os.path.join(working_directory, directory)
    abs_target = os.path.abspath(full_directory)
    if not os.path.isdir(abs_target):
        return f'Error: "{directory}" is not a directory'
    if not abs_target.startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    out = ""
    content_list = os.listdir(full_directory)
    for file in content_list:
        item = os.path.join(abs_target, file)
        out += f"- {file}: file_size={os.path.getsize(item)} bytes, is_dir={os.path.isdir(item)}\n"
    return out