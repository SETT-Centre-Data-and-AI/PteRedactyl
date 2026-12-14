class MissingRegexRecogniserError(KeyError):
    """Exception raised when a regex recogniser is requested but not found in the
    supported regex_entities list.

    Attributes:
        message (str): The error message.
    """

    def __init__(
        self,
        message: str = "No regex settings could detected in pteredactyl.regex_entities",
    ):
        super().__init__(message)
        self.message = message


class ModelDownloadCertificateError(RuntimeError):
    """Raised when certificate verification fails while downloading a model."""

    def __init__(self, model_name: str):
        self.model_name = model_name
        super().__init__(
            f"TLS certificate verification failed while downloading model "
            f"'{model_name}'. Configure Python to trust the server or proxy "
            "certificate. On Windows, if the certificate is already trusted by "
            "Windows, run `uv pip install --python "
            ".venv\\Scripts\\python.exe pip-system-certs` from the project "
            "directory, then restart Jupyter. Otherwise, set "
            "`REQUESTS_CA_BUNDLE` and `SSL_CERT_FILE` to an approved CA bundle, "
            "or install the model locally."
        )
