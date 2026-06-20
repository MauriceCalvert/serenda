import os
import inspect

def get_project_path(platform: str, target_file: str):
    if platform == 'pc':
        # Given a directory under the root 'Barock', get the relative path from the caller
        # Suppose target_file = 'data/testing'
        # and the caller is 'D:\projects\Barock\source\unittests\roundtrip.py'
        # The relative path is '..\\..\\data\\testing'
        root_dir_name = 'barok'
        # Dynamically get the path of the caller script
        caller_frame = inspect.stack()[1]
        caller_file = caller_frame.filename  # 'D:\\projects\\Barock\\source\\unittests\\roundtrip.py'
        caller_dir = os.path.dirname(os.path.abspath(caller_file))  # 'D:\\projects\\Barock\\source\\unittests'
        # Find the root directory path for the caller
        caller_root_index = caller_dir.find(root_dir_name)  # 12
        if caller_root_index == -1:
            raise ValueError(f"Caller script is not within the '{root_dir_name}' directory")
        caller_root_dir = caller_dir[:caller_root_index + len(root_dir_name)]  # 'D:\\projects\\Barock'
        # Compute the absolute path of the target file
        target_file_absolute = os.path.join(caller_root_dir, target_file)  # 'D:\\projects\\Barock\\data/testing'
        # Compute the relative path from the caller's directory to the target file
        # relative_path = os.path.relpath(target_file_absolute, start=caller_dir)  # '..\\..\\data\\testing'
        target_file_absolute = target_file_absolute.replace('/', '\\')
        return target_file_absolute  # relative_path
    else:
        """
        Constructs the absolute path to a target file or directory within the Colab project.
        Parameters:
            target_file (str): Path to the target file or directory relative to the project root.
        Returns:
            str: Absolute path to the target file within the Colab environment.
        """
        # Define Colab's root directory
        project_root_dir = '.'
        # Join with target file to get absolute path
        target_file_absolute = os.path.join(project_root_dir, target_file)
        # Convert to appropriate format for cross-OS compatibility
        target_file_absolute = os.path.normpath(target_file_absolute)
        return target_file_absolute
