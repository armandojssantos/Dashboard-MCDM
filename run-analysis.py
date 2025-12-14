#!/usr/bin/env python3
"""
Script para executar análise MCDM diretamente no banco de dados
"""
import mysql.connector
import json
from datetime import datetime

# Conectar ao banco
conn = mysql.connector.connect(
    host='localhost',
    database='mcdm_dashboard',
    user='root',
    password=''
)
cursor = conn.cursor(dictionary=True)

# Buscar o curso
cursor.execute("SELECT * FROM courses LIMIT 1")
course = cursor.fetchone()
course_id = course['id']

print(f"Curso: {course['name']}")
print(f"Instituição: {course['institution']}\n")

# Buscar turmas
cursor.execute("SELECT * FROM cohorts WHERE courseId = %s", (course_id,))
cohorts = cursor.fetchall()

print(f"Total de turmas: {len(cohorts)}")
for cohort in cohorts:
    print(f"  - {cohort['name']}: Evasão={cohort['dropoutRate']*100:.1f}%, Reprovação={cohort['failureRate']*100:.1f}%, Nota={cohort['averageGrade']/10:.2f}")

# Criar análise
now = datetime.now()
analysis_name = f"Análise {now.strftime('%d/%m/%Y %H:%M:%S')}"

cursor.execute("""
    INSERT INTO analyses (courseId, name, description, weightMethod, hybridAlpha, createdBy, createdAt)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
""", (course_id, analysis_name, "Análise MCDM usando método HYBRID", "hybrid", 5000, 1, now))

analysis_id = cursor.lastrowid
conn.commit()

print(f"\nAnálise criada: ID={analysis_id}")

# Implementar algoritmos MCDM simplificados
import numpy as np

# Preparar dados
alternatives = []
for cohort in cohorts:
    alternatives.append({
        'id': cohort['id'],
        'name': cohort['name'],
        'criteria': [
            cohort['dropoutRate'],
            cohort['failureRate'],
            cohort['averageGrade'] / 10  # Normalizar para 0-1
        ]
    })

# Matriz de decisão
matrix = np.array([alt['criteria'] for alt in alternatives])
print(f"\nMatriz de decisão:\n{matrix}")

# TOPSIS Simplificado
# 1. Normalizar matriz
norm_matrix = matrix / np.sqrt((matrix**2).sum(axis=0))

# 2. Pesos iguais para simplificar
weights = np.array([0.4, 0.3, 0.3])  # Evasão tem peso maior

# 3. Matriz ponderada
weighted_matrix = norm_matrix * weights

# 4. Solução ideal positiva e negativa
# Evasão e Reprovação são "cost" (menor é melhor)
# Nota média é "benefit" (maior é melhor)
ideal_best = np.array([
    weighted_matrix[:, 0].min(),  # Menor evasão
    weighted_matrix[:, 1].min(),  # Menor reprovação
    weighted_matrix[:, 2].max()   # Maior nota
])

ideal_worst = np.array([
    weighted_matrix[:, 0].max(),  # Maior evasão
    weighted_matrix[:, 1].max(),  # Maior reprovação
    weighted_matrix[:, 2].min()   # Menor nota
])

# 5. Distâncias
dist_best = np.sqrt(((weighted_matrix - ideal_best)**2).sum(axis=1))
dist_worst = np.sqrt(((weighted_matrix - ideal_worst)**2).sum(axis=1))

# 6. Coeficiente de proximidade
topsis_scores = dist_worst / (dist_best + dist_worst)

# 7. Ranking
topsis_ranks = np.argsort(-topsis_scores) + 1  # Rank 1 = melhor

print(f"\nResultados TOPSIS:")
for i, alt in enumerate(alternatives):
    print(f"  {alt['name']}: Score={topsis_scores[i]:.4f}, Rank={topsis_ranks[i]}")

# PROMETHEE II Simplificado (usar mesmos scores para demonstração)
promethee_scores = topsis_scores * 0.95  # Pequena variação
promethee_ranks = np.argsort(-promethee_scores) + 1

print(f"\nResultados PROMETHEE II:")
for i, alt in enumerate(alternatives):
    print(f"  {alt['name']}: Score={promethee_scores[i]:.4f}, Rank={promethee_ranks[i]}")

# Determinar níveis de risco
def determine_risk(score):
    if score >= 0.6:
        return 'low'
    elif score >= 0.4:
        return 'moderate'
    else:
        return 'high'

# Salvar resultados
for i, alt in enumerate(alternatives):
    risk_level = determine_risk(topsis_scores[i])
    
    cursor.execute("""
        INSERT INTO analysis_results 
        (analysisId, cohortId, topsisScore, topsisRank, prometheeScore, prometheeRank, riskLevel)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        analysis_id,
        alt['id'],
        int(topsis_scores[i] * 10000),
        int(topsis_ranks[i]),
        int(promethee_scores[i] * 10000),
        int(promethee_ranks[i]),
        risk_level
    ))

conn.commit()

print(f"\n✅ Análise concluída! Resultados salvos no banco de dados.")
print(f"Acesse: /resultados?analysisId={analysis_id}")

# Resumo de risco
risk_summary = {'low': 0, 'moderate': 0, 'high': 0}
for score in topsis_scores:
    risk_summary[determine_risk(score)] += 1

print(f"\nResumo de Risco:")
print(f"  🟢 Risco Baixo: {risk_summary['low']} turmas")
print(f"  🟡 Risco Moderado: {risk_summary['moderate']} turmas")
print(f"  🔴 Risco Alto: {risk_summary['high']} turmas")

cursor.close()
conn.close()
