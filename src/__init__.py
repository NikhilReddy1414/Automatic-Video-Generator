# Core package init (Lazy-loaded to avoid pre-import dependency failures)
def get_pipeline():
    from .pipeline import ShortsPipeline
    return ShortsPipeline

__all__ = ["get_pipeline"]
