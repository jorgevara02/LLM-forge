from collections.abc import Callable, Sequence
from typing import Protocol

from src.models.domain import ModelInfo, NewModel, RegisteredModel


class ModelStore(Protocol):
    def storage(self) -> tuple[int, int, int]: ...

    def remove_dir(self, dir: str) -> None: ...


class ModelsHub(Protocol):
    def get_model_info(self, repo_id: str) -> ModelInfo: ...

    def download(self, model_id: str, sha: str, destination: str) -> str: ...


class ModelRepository(Protocol):
    def get_model_by_name(self, model_name: str) -> RegisteredModel | None:
        """Returns the registered model with the given name.

        Whether a missing model is an error depends on the use case, so
        that decision belongs to the caller, not to this port.

        Returns:
            The matching record, or None if no model is registered under
            that name.
        """
        ...

    def get_models(self) -> Sequence[RegisteredModel]: ...

    def register_model(self, model: NewModel) -> RegisteredModel: ...

    def delete_model(self, model_id: int) -> None: ...


class JobRunner(Protocol):
    def submit(self, func: Callable, *args: object) -> None: ...
