class ModelNotFoundError(Exception):
    def __init__(self, model_name: str):
        super().__init__(f"El modelo '{model_name}' no se encontró en la base de datos")
        self.model_name = model_name


class ModelAlreadyExistsError(Exception):
    def __init__(self, model_name: str):
        super().__init__(f"El modelo '{model_name}' ya se encuentra en la base de datos")
        self.model_name = model_name


class HubModelNotFoundError(Exception):
    def __init__(self, repo_id: str):
        super().__init__(f"El modelo '{repo_id}' no existe en el hub de modelos")
        self.repo_id = repo_id


class GatedModelError(Exception):
    def __init__(self, repo_id: str):
        super().__init__(f"El modelo '{repo_id}' requiere acceso aprobado")
        self.repo_id = repo_id


class InsufficientDiskError(Exception):
    def __init__(self):
        super().__init__("Espacio en disco insuficiente")
