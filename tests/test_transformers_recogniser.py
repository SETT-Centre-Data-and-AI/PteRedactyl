from types import SimpleNamespace
from unittest.mock import Mock

from pteredactyl.recognisers import transformers_recogniser


def test_load_pipeline_does_not_pass_removed_framework_argument(monkeypatch):
    model = object()
    tokenizer = object()
    model_loader = Mock(return_value=model)
    tokenizer_loader = Mock(return_value=tokenizer)
    pipeline_factory = Mock(return_value=object())

    monkeypatch.setattr(
        transformers_recogniser,
        "_get_config",
        lambda model_path: {"PRESIDIO_SUPPORTED_ENTITIES": ["PERSON"]},
    )
    monkeypatch.setattr(
        transformers_recogniser,
        "AutoModelForTokenClassification",
        SimpleNamespace(from_pretrained=model_loader),
    )
    monkeypatch.setattr(
        transformers_recogniser,
        "AutoTokenizer",
        SimpleNamespace(from_pretrained=tokenizer_loader),
    )
    monkeypatch.setattr(transformers_recogniser, "pipeline", pipeline_factory)
    monkeypatch.setattr(
        transformers_recogniser.torch.cuda, "is_available", lambda: False
    )

    recogniser = transformers_recogniser.TransformersRecogniser(
        model_path="example/model",
        supported_entities=["PERSON"],
    )
    recogniser.aggregation_mechanism = "simple"
    recogniser.ignore_labels = ["O"]

    recogniser._load_pipeline()

    pipeline_factory.assert_called_once_with(
        "ner",
        model=model,
        tokenizer=tokenizer,
        aggregation_strategy="simple",
        device=-1,
        ignore_labels=["O"],
    )
    assert recogniser.is_loaded
