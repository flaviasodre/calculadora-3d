def custo_filamento(filamento_kg, gramas):
    return (filamento_kg / 1000) * gramas


def custo_energia(tempo_h, potencia_kw, custo_kwh):
    return tempo_h * potencia_kw * custo_kwh


def custo_espaco(tempo_h, custo_mensal, horas_mes):
    return (custo_mensal / horas_mes) * tempo_h


def custo_producao(filamento, energia, espaco):
    return filamento + energia + espaco


def preco_venda(custo, markup):
    return custo * (1 + markup / 100)


def lucro_bruto(preco, custo):
    return preco - custo


def lucro_liquido(preco, custo, taxas):
    return preco - custo - (preco * taxas / 100)
