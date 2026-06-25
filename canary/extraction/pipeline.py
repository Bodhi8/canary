"""
canary.extraction.pipeline
===========================
Stub implementation. Full NLP extraction pipeline coming in v0.2.

The extraction pipeline converts raw SignalRecords into structured graph
entities and relationships using:
- SciBERT-based named entity recognition (domain-adaptive)
- SPECTER2 dense embeddings for concept similarity
- Entity resolution against ROR, LEI, NPI, ORCID registries
- Implicit relationship inference from co-occurrence and embeddings

See: https://github.com/Bodhi8/canary/issues/7
"""
from loguru import logger


class ExtractionPipeline:
    """
    Stub extraction pipeline.
    
    Planned implementation: multi-domain NER + entity resolution + embedding.
    Contributions welcome — see CONTRIBUTING.md.
    """

    def process(self, record):
        logger.warning(
            "[extraction] ExtractionPipeline is not yet implemented. "
            "Returning empty extraction. "
            "See https://github.com/Bodhi8/canary/issues/7 to contribute."
        )
        return {"entities": [], "relationships": [], "embeddings": []}
