import sys, pathlib, copy
import pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.core.knowledge_base import KnowledgeBase
from src.services.data_loader import load_sample_students, load_raw

@pytest.fixture(scope="session")
def kb():
    return KnowledgeBase.load()

@pytest.fixture
def students():
    return {s["student_id"]: s for s in load_sample_students()}

@pytest.fixture
def raw():
    return copy.deepcopy(load_raw())
