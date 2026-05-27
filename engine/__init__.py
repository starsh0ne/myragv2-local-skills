from .dify_skill import dify_query, dify_skill_spec
from .vector_skill import search_and_classify, vector_skill_spec
from .reason_skill import reasoned_answer, reason_skill_spec

SKILLS = {
    "dify_query": dify_query,
    "search_and_classify": search_and_classify,
    "reasoned_answer": reasoned_answer,
}

SKILL_SPECS = [dify_skill_spec, vector_skill_spec, reason_skill_spec]
