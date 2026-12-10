def is_administrator(user):
    return (
        user.is_authenticated
        and user.is_active
        and user.is_staff
        and user.perfil == "administrador"
    )