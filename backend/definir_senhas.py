import bcrypt
from getpass import getpass

from backend.database import obter_conexao

contas = [
    "admin@musiclist.com",
    "ana@musiclist.com",
    "carlos@musiclist.com",
    "bruno@musiclist.com",
    "mariana@musiclist.com"
]

conexao = obter_conexao()
cursor = conexao.cursor()

try:
    for email in contas:
        print(f"\nDefinindo senha para: {email}")

        senha = getpass("Nova senha: ")
        confirmacao = getpass("Confirme a senha: ")

        if senha != confirmacao:
            print("As senhas não coincidem. Conta ignorada.")
            continue

        if len(senha) < 8:
            print("A senha deve ter pelo menos 8 caracteres.")
            continue

        senha_hash = bcrypt.hashpw(
            senha.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        cursor.execute(
            """
            UPDATE usuario
            SET senha = %s
            WHERE email = %s
            """,
            (senha_hash, email)
        )

        if cursor.rowcount:
            print("Senha atualizada!")
        else:
            print("Usuário não encontrado.")

    conexao.commit()

finally:
    cursor.close()
    conexao.close()
