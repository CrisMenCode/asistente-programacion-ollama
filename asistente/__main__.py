"""Arranca el servidor de desarrollo en la propia máquina."""

import argparse

import uvicorn


def main() -> None:
    parser = argparse.ArgumentParser(description="Abrir el asistente virtual de programación.")
    parser.add_argument("--puerto", type=int, default=8086)
    args = parser.parse_args()
    uvicorn.run("asistente.api:app", host="127.0.0.1", port=args.puerto)


if __name__ == "__main__":
    main()
