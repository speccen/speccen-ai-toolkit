class AppError(Exception):
    status = 500


class NotFound(AppError):
    status = 404


class Invalid(AppError):
    status = 422
