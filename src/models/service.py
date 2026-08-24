from collections.abc import Sequence

from src.config import get_settings
from src.models.domain import NewModel, RegisteredModel
from src.models.exceptions import InsufficientDiskError, ModelNotFoundError
from src.models.protocols import JobRunner, ModelRepository, ModelsHub, ModelStore


class ModelService:
    def __init__(
        self,
        models_hub: ModelsHub,
        store: ModelStore,
        repo: ModelRepository,
        job_runner: JobRunner,
    ):
        self.models_hub = models_hub
        self.store = store
        self.repo = repo
        self.job_runner = job_runner
        self.cfg = get_settings()

    def download_model(self, repo_id: str) -> RegisteredModel:
        org, model_name = repo_id.split("/")
        print("Checking if model is already available...")
        if (db_model := self.repo.get_model_by_name(model_name)) is not None:
            print(f"The model {model_name} is already registered")
            return db_model

        print(f"The model {model_name} is not available, downloading...")

        hub_model = self.models_hub.get_model_info(repo_id)
        print("Model info from the hub: ", hub_model)

        if self.store.storage()[2] < hub_model.size_bytes:
            raise InsufficientDiskError
        print(
            f"Enough space to downloand the model of {round(hub_model.size_gib, 2)} GiB size"
        )
        db_model = self.repo.register_model(
            NewModel(
                name=model_name,
                org=org,
                sha=hub_model.sha,
                size_bytes=hub_model.size_bytes,
            )
        )

        print("Downloading...")
        self.job_runner.submit(
            self.models_hub.download,
            repo_id,
            db_model.sha,
            # Model name without the organization prefix, e.g. "Qwen3.6" instead of "Qwen/Qwen3.6"
            str(self.cfg.models_root_dir / model_name),
        )

        return db_model

    def delete_model(self, model_name: str) -> None:
        print(f"Deleting model {model_name}...")
        db_model = self.repo.get_model_by_name(model_name)
        if db_model is None:
            raise ModelNotFoundError(model_name)

        self.repo.delete_model(db_model.id)
        self.store.remove_dir(db_model.name)

    def list_models(self) -> Sequence[RegisteredModel]:
        return self.repo.get_models()


if __name__ == "__main__":
    from src.db.base import init_db
    from src.infrastructure.huggingface.hub import HuggingFaceHub
    from src.infrastructure.huggingface.storage import HuggingFaceModelStore
    from src.infrastructure.job_runner import ThreadPoolJobRunner
    from src.models.repository import SQLiteRepository

    settings = get_settings()
    init_db()
    job_runner = ThreadPoolJobRunner()

    service = ModelService(
        models_hub=HuggingFaceHub(
            hf_token=settings.hf_token.get_secret_value() if settings.hf_token else None
        ),
        store=HuggingFaceModelStore(settings.models_root_dir),
        repo=SQLiteRepository(),
        job_runner=job_runner,
    )
    service.download_model("Qwen/Qwen3.5-0.8B")
    # print(*service.list_models(), sep="\n")
    # service.delete_model("Qwen3.5-0.8B")

    job_runner.shutdown(wait=True)
