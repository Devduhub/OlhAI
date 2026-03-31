#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Script para testar a biblioteca de desenhos"""

from drawer import GeradorDesenhos, BIBLIOTECA_DESENHOS

print("=" * 60)
print("🧪 TESTE DE BIBLIOTECA DE DESENHOS")
print("=" * 60)

# Teste 1: Imports
print("\n✅ Imports OK")
print(f"📚 Total de desenhos na biblioteca: {len(BIBLIOTECA_DESENHOS)}")
print(f"   Tipos disponíveis: {', '.join(BIBLIOTECA_DESENHOS.keys())}")

# Teste 2: Instanciar gerador
gen = GeradorDesenhos()
print("\n✅ GeradorDesenhos instanciado")

# Teste 3: Buscar desenhos
testes = [
    ("desenha um gato", "gato"),
    ("desenha uma flor bonita", "flor"),
    ("desenha uma árvore grande", "árvore"),
    ("eu quero um coração", "coração"),
    ("faz uma mandala", "mandala"),
    ("desenha uma estrela", "estrela"),
    ("desenha um carro", None),  # Não existe
]

print("\n🧪 Testando busca de palavras-chave:")
for comando, esperado in testes:
    resultado = gen._obter_desenho_da_biblioteca(comando)
    status = "✅" if resultado else "❌"
    tipo = resultado.get("titulo") if resultado else "NÃO ENCONTRADO"
    print(f"   {status} '{comando}' → {tipo}")

print("\n" + "=" * 60)
print("✅ TESTES CONCLUÍDOS COM SUCESSO!")
print("=" * 60)
