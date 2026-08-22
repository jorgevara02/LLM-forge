from huggingface_hub import HfApi
from huggingface_hub.errors import (
    GatedRepoError,
    RepositoryNotFoundError,
    RevisionNotFoundError,
)

from src.models.domain import ModelInfo
from src.models.exceptions import GatedModelError, ModelNotFoundError


class HuggingFaceHub:
    def __init__(self, hf_token: str | None = None):
        self.api = HfApi(token=hf_token)
        if hf_token is None:
            print("[Info] Not HuggingFace token provided")

    def get_model_info(self, repo_id: str, revision: str | None = None) -> ModelInfo:
        try:
            info = self.api.model_info(repo_id, revision=revision, files_metadata=True)
        except GatedRepoError as e:
            raise GatedModelError(repo_id) from e
        except (RepositoryNotFoundError, RevisionNotFoundError) as e:
            raise ModelNotFoundError(repo_id) from e

        if info.sha is None:
            raise ModelNotFoundError(repo_id)

        return ModelInfo(
            repo_id=info.id,
            sha=info.sha,
            size_bytes=sum(sibling.size or 0 for sibling in info.siblings or []),
            gated=bool(info.gated),
        )

    def download(self, model_id: str, sha: str, destination: str) -> str:
        try:
            model_path = self.api.snapshot_download(
                repo_id=model_id,
                revision=sha,
                local_dir=destination,
            )
            return model_path
        except (RepositoryNotFoundError, RevisionNotFoundError) as e:
            raise ModelNotFoundError(model_id) from e
