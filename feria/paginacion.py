from flask import request


def paginar(db, sql_base, params=()):
    """Devuelve (filas, info) usando ?pagina= y ?por_pagina= (por defecto 50)."""
    def entero(nombre, defecto, maximo):
        texto = request.args.get(nombre, "")
        return min(int(texto), maximo) if texto.isdecimal() and int(texto) > 0 else defecto

    por_pagina = entero("por_pagina", 50, 500)
    total = db.execute(f"SELECT COUNT(*) FROM ({sql_base})", params).fetchone()[0]
    paginas = max(1, -(-total // por_pagina))
    pagina = min(entero("pagina", 1, 10**6), paginas)
    filas = db.execute(f"{sql_base} LIMIT ? OFFSET ?", (*params, por_pagina, (pagina - 1) * por_pagina)).fetchall()
    return filas, {"pagina": pagina, "paginas": paginas, "total": total, "por_pagina": por_pagina}
