from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class User:
    id: int
    nome: str
    email: str
    tipo: str


@dataclass(frozen=True)
class Product:
    id: int
    nome: str
    descricao: str
    preco: float
    estoque: int
    categoria: str
    ativo: int
    criado_em: Optional[str]
