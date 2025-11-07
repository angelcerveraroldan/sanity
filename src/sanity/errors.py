class SanityError(Exception):
    pass


class ButaneNotFound(SanityError):
    """
    The butane binary was not found
    """
    pass


class ButaneFailed(SanityError):
    """
    Running butane command yielded an error
    """
    pass
