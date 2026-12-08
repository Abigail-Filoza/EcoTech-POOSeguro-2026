from view.menus import menu_inicial, menu_usuario

def main():
    programa_activo = True
    usuario = None

    while programa_activo:
        if usuario:  # hay sesión iniciada: menú del usuario
            usuario = menu_usuario(usuario)
        else:  # sin sesión: menú principal
            usuario, programa_activo = menu_inicial(usuario)

if __name__ == "__main__":
    main()
