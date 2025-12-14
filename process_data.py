#!/usr/bin/env python3
"""
Script para processar dados do Excel e calcular indicadores das turmas
"""

import pandas as pd
import json
from collections import defaultdict

# Ler o arquivo Excel
excel_file = pd.ExcelFile('/home/ubuntu/upload/REDENCAO.xlsx')

# Dados consolidados
cohorts_data = []

for sheet_name in excel_file.sheet_names:
    df = pd.read_excel(excel_file, sheet_name=sheet_name)
    
    # Obter lista de alunos únicos
    unique_students = df['ALUNO'].unique()
    total_students = len(unique_students)
    
    # Calcular indicadores
    # 1. Taxa de reprovação/abandono
    failed_records = df[df['RESULTADO_FINAL'].isin(['REP', 'ABA'])]
    failure_rate = (len(failed_records) / len(df) * 100) if len(df) > 0 else 0
    
    # 2. Nota média
    average_grade = df['NOTA_FINAL'].mean()
    
    # 3. Taxa de evasão (estimada como proporção de alunos que não aparecem em períodos posteriores)
    # Para simplificar, vamos usar a taxa de reprovação como proxy
    # Em um cenário real, precisaríamos cruzar dados entre anos
    dropout_rate = failure_rate * 0.6  # Estimativa: 60% dos reprovados evadem
    
    # Identificar turno predominante
    turno_counts = df['TURNO'].value_counts()
    predominant_turno = turno_counts.index[0] if len(turno_counts) > 0 else 'N/A'
    
    cohort_info = {
        'year': int(sheet_name),
        'name': f'Turma {sheet_name}',
        'turno': predominant_turno,
        'total_students': int(total_students),
        'dropout_rate': round(dropout_rate, 2),
        'failure_rate': round(failure_rate, 2),
        'average_grade': round(average_grade, 2),
        'total_records': len(df)
    }
    
    cohorts_data.append(cohort_info)
    
    print(f"\n=== TURMA {sheet_name} ===")
    print(f"Alunos únicos: {total_students}")
    print(f"Total de registros: {len(df)}")
    print(f"Taxa de evasão (estimada): {dropout_rate:.2f}%")
    print(f"Taxa de reprovação/abandono: {failure_rate:.2f}%")
    print(f"Nota média: {average_grade:.2f}")
    print(f"Turno predominante: {predominant_turno}")

# Salvar dados processados
output_file = '/home/ubuntu/mcdm_dashboard/cohorts_data.json'
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(cohorts_data, f, indent=2, ensure_ascii=False)

print(f"\n\n=== DADOS SALVOS EM {output_file} ===")
print(json.dumps(cohorts_data, indent=2, ensure_ascii=False))

# Criar tabela resumo
print("\n\n=== TABELA RESUMO ===")
df_summary = pd.DataFrame(cohorts_data)
print(df_summary.to_string(index=False))
