from pathlib import Path

def get_module_root() -> Path:
    return Path(__file__).parent.parent

def get_project_root() -> Path:
    return get_module_root().parent

if __name__ == "__main__":
    print(get_module_root())
    print(get_project_root())