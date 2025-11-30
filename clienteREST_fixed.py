# clienteREST_fixed.py
import requests
import sys

BASE = "http://localhost:5000/api/books"
TOKEN = "meu-token-seguro-123"  # deve bater com AUTH_TOKEN do servidor
HEADERS = {"Authorization": f"Bearer {TOKEN}",
           "Content-Type": "application/json"}


def listar():
    r = requests.get(BASE, headers=HEADERS)
    print(r.status_code, r.text)


def criar(title, author, year=None, email=None):
    payload = {"title": title, "author": author}
    if year:
        payload["year"] = int(year)
    if email:
        payload["email"] = email
    r = requests.post(BASE, json=payload, headers=HEADERS)
    print(r.status_code, r.text)


def obter(book_id):
    r = requests.get(f"{BASE}/{book_id}", headers=HEADERS)
    print(r.status_code, r.text)


def atualizar(book_id, **fields):
    r = requests.put(f"{BASE}/{book_id}", json=fields, headers=HEADERS)
    print(r.status_code, r.text)


def deletar(book_id):
    r = requests.delete(f"{BASE}/{book_id}", headers=HEADERS)
    print(r.status_code, r.text)


def usage():
    print(
        "Uso: python clienteREST_fixed.py [listar|criar|obter|atualizar|deletar] [args...]")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        usage()
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "listar":
        listar()
    elif cmd == "criar":
        # exemplo: criar "Titulo" "Autor" 2020 "email@ex.com"
        if len(sys.argv) < 4:
            print("criar requires title and author")
            sys.exit(1)
        title = sys.argv[2]
        author = sys.argv[3]
        year = sys.argv[4] if len(sys.argv) >= 5 else None
        email = sys.argv[5] if len(sys.argv) >= 6 else None
        criar(title, author, year, email)
    elif cmd == "obter":
        obter(int(sys.argv[2]))
    elif cmd == "atualizar":
        # exemplo: atualizar 1 title="Novo Titulo" year=2021
        book_id = int(sys.argv[2])
        # parse key=val pairs
        kv = {}
        for arg in sys.argv[3:]:
            if '=' in arg:
                k, v = arg.split('=', 1)
                if k in ('year',):
                    v = int(v)
                kv[k] = v
        atualizar(book_id, **kv)
    elif cmd == "deletar":
        deletar(int(sys.argv[2]))
    else:
        usage()
