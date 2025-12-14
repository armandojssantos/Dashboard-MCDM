#!/usr/bin/env node
/**
 * Script para popular o banco de dados com dados reais do artigo
 */

import { drizzle } from 'drizzle-orm/mysql2';
import mysql from 'mysql2/promise';
import { readFileSync } from 'fs';
import { courses, cohorts, criteria, riskThresholds } from './drizzle/schema.js';

const DATABASE_URL = process.env.DATABASE_URL;

if (!DATABASE_URL) {
  console.error('DATABASE_URL não configurada');
  process.exit(1);
}

// Conectar ao banco
const connection = await mysql.createConnection(DATABASE_URL);
const db = drizzle(connection);

console.log('✅ Conectado ao banco de dados');

try {
  // Ler dados processados
  const cohortsData = JSON.parse(readFileSync('./cohorts_data.json', 'utf-8'));
  
  console.log('\n📊 Dados carregados:', cohortsData.length, 'turmas');
  
  // Criar curso
  console.log('\n🎓 Criando curso...');
  const [courseResult] = await db.insert(courses).values({
    name: 'Engenharia de Software',
    code: 'ES',
    institution: 'UEPA - Campus Redenção',
    description: 'Curso de Engenharia de Software do campus Redenção da Universidade do Estado do Pará',
    createdBy: 1, // Admin user
  });
  
  const courseId = Number(courseResult.insertId);
  console.log('✅ Curso criado com ID:', courseId);
  
  // Criar critérios padrão
  console.log('\n📋 Criando critérios de avaliação...');
  await db.insert(criteria).values([
    {
      courseId,
      name: 'Taxa de Evasão',
      code: 'evasao',
      description: 'Percentual de alunos que abandonaram o curso',
      type: 'cost', // Menor é melhor
      ahpWeight: 4000, // 0.40 (40%)
      isActive: 1,
    },
    {
      courseId,
      name: 'Taxa de Reprovação/Abandono',
      code: 'reprovacao',
      description: 'Percentual de reprovações e abandonos em disciplinas',
      type: 'cost', // Menor é melhor
      ahpWeight: 3500, // 0.35 (35%)
      isActive: 1,
    },
    {
      courseId,
      name: 'Nota Média',
      code: 'nota_media',
      description: 'Média das notas dos alunos',
      type: 'benefit', // Maior é melhor
      ahpWeight: 2500, // 0.25 (25%)
      isActive: 1,
    },
  ]);
  console.log('✅ Critérios criados');
  
  // Criar limiares de risco
  console.log('\n⚠️  Criando limiares de risco...');
  await db.insert(riskThresholds).values({
    courseId,
    topsisLowThreshold: 5000,      // 0.50 - Acima disso = risco baixo
    topsisModerateThreshold: 3000, // 0.30 - Entre 0.30 e 0.50 = risco moderado
    dropoutLowThreshold: 500,      // 5% - Abaixo disso = risco baixo
    dropoutModerateThreshold: 1000, // 10% - Entre 5% e 10% = risco moderado
  });
  console.log('✅ Limiares de risco configurados');
  
  // Criar turmas
  console.log('\n👥 Criando turmas...');
  for (const cohortData of cohortsData) {
    await db.insert(cohorts).values({
      courseId,
      year: cohortData.year,
      semester: 1,
      name: cohortData.name,
      dropoutRate: Math.round(cohortData.dropout_rate),
      failureRate: Math.round(cohortData.failure_rate),
      averageGrade: Math.round(cohortData.average_grade * 100), // Converter para escala 0-1000
      initialStudents: cohortData.total_students,
      currentStudents: Math.round(cohortData.total_students * (1 - cohortData.dropout_rate / 100)),
      notes: `Turno: ${cohortData.turno}. Total de registros: ${cohortData.total_records}`,
      createdBy: 1,
    });
    console.log(`  ✓ ${cohortData.name} criada`);
  }
  
  console.log('\n✅ Todas as turmas foram criadas com sucesso!');
  console.log('\n📈 Resumo:');
  console.log(`  - Curso ID: ${courseId}`);
  console.log(`  - Turmas: ${cohortsData.length}`);
  console.log(`  - Critérios: 3`);
  console.log(`  - Limiares de risco: Configurados`);
  
  console.log('\n🎯 Próximo passo: Acesse o dashboard e execute uma análise MCDM!');
  
} catch (error) {
  console.error('\n❌ Erro ao popular banco de dados:', error);
  process.exit(1);
} finally {
  await connection.end();
}
