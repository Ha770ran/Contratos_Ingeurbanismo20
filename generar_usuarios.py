# generar_usuarios.py
"""Crea 'auth_users.json' con contraseñas HASHEADAS (sin texto plano en el repo).
Uso:  python generar_usuarios.py
"""
import json, getpass
from werkzeug.security import generate_password_hash

usuarios = {}
print("Crea los usuarios. Deja el usuario vacío para terminar.\n")
while True:
    u = input("Usuario: ").strip()
    if not u:
        break
    rol = ""
    while rol not in ("editor", "lector"):
        rol = input("  Rol (editor/lector): ").strip().lower()
    clave = getpass.getpass("  Contraseña: ")
    usuarios[u.lower()] = {"password_hash": generate_password_hash(clave), "rol": rol}
    print(f"  OK {u} ({rol}) agregado.\n")

with open("auth_users.json", "w", encoding="utf-8") as fh:
    json.dump(usuarios, fh, indent=2, ensure_ascii=False)
print(f"Listo: {len(usuarios)} usuario(s) escritos en auth_users.json")
