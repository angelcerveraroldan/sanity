class SanityError(Exception):
    pass


class BinaryNotFound(SanityError):
    """
    We needed to execute some binary, but it waas not found in PATH
    """
    pass


class ButaneNotFound(BinaryNotFound):
    """
    The butane binary was not found
    """
    pass


class IgnitionNotFound(BinaryNotFound):
    """
    The ignition binary was not found
    """
    pass


class QemuNotFound(BinaryNotFound):
    """
    The qemu binary was not found
    """
    pass


class PodmanNotFound(BinaryNotFound):
    """
    The podman binary was not found
    """
    pass


class ButaneFailed(SanityError):
    """
    Running butane command yielded an error
    """
    pass
