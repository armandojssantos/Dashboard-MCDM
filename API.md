# Documentação da API - Dashboard MCDM

Este documento descreve a API do Dashboard MCDM, implementada usando tRPC para comunicação type-safe entre cliente e servidor.

## Visão Geral

A API é organizada em routers temáticos, cada um agrupando procedimentos relacionados. Todos os procedimentos retornam dados tipados automaticamente, eliminando a necessidade de documentação manual de schemas.

## Autenticação

A maioria dos procedimentos requer autenticação via OAuth 2.0. O sistema utiliza cookies HTTP-only para armazenar tokens de sessão.

### Procedimentos Públicos vs. Protegidos

- **Públicos**: Podem ser acessados sem autenticação
- **Protegidos**: Requerem usuário autenticado (token válido)

## Routers Disponíveis

### 1. Auth Router (`auth.*`)

Gerencia autenticação e sessões de usuário.

#### `auth.me`
- **Tipo**: Query (protegido)
- **Descrição**: Retorna informações do usuário autenticado
- **Parâmetros**: Nenhum
- **Retorno**: 
  ```typescript
  {
    id: number;
    openId: string;
    name: string | null;
    email: string | null;
    role: 'user' | 'admin';
    createdAt: Date;
    lastSignedIn: Date;
  } | null
  ```

#### `auth.logout`
- **Tipo**: Mutation (público)
- **Descrição**: Encerra a sessão do usuário
- **Parâmetros**: Nenhum
- **Retorno**: `{ success: true }`

### 2. Courses Router (`courses.*`)

Gerencia cursos acadêmicos.

#### `courses.list`
- **Tipo**: Query (público)
- **Descrição**: Lista todos os cursos cadastrados
- **Parâmetros**: Nenhum
- **Retorno**: Array de cursos
  ```typescript
  Array<{
    id: number;
    name: string;
    institution: string;
    createdAt: Date;
  }>
  ```

#### `courses.create`
- **Tipo**: Mutation (público)
- **Descrição**: Cria um novo curso
- **Parâmetros**:
  ```typescript
  {
    name: string;        // Nome do curso
    institution: string; // Nome da instituição
  }
  ```
- **Retorno**: ID do curso criado
  ```typescript
  { id: number }
  ```

#### `courses.getById`
- **Tipo**: Query (público)
- **Descrição**: Busca um curso por ID
- **Parâmetros**:
  ```typescript
  { id: number }
  ```
- **Retorno**: Dados completos do curso ou null

### 3. Cohorts Router (`cohorts.*`)

Gerencia turmas acadêmicas.

#### `cohorts.list`
- **Tipo**: Query (público)
- **Descrição**: Lista turmas de um curso
- **Parâmetros**:
  ```typescript
  { courseId: number }
  ```
- **Retorno**: Array de turmas com indicadores
  ```typescript
  Array<{
    id: number;
    courseId: number;
    name: string;
    year: number;
    initialStudents: number;
    currentStudents: number;
    dropoutRate: number;      // Taxa de evasão (0-100)
    failureRate: number;       // Taxa de reprovação (0-100)
    averageGrade: number;      // Nota média (0-10)
    createdAt: Date;
  }>
  ```

#### `cohorts.create`
- **Tipo**: Mutation (público)
- **Descrição**: Cria uma nova turma
- **Parâmetros**:
  ```typescript
  {
    courseId: number;
    name: string;
    year: number;
    initialStudents: number;
    currentStudents: number;
    dropoutRate: number;
    failureRate: number;
    averageGrade: number;
  }
  ```
- **Retorno**: ID da turma criada
  ```typescript
  { id: number }
  ```

#### `cohorts.update`
- **Tipo**: Mutation (público)
- **Descrição**: Atualiza dados de uma turma
- **Parâmetros**:
  ```typescript
  {
    id: number;
    name?: string;
    year?: number;
    initialStudents?: number;
    currentStudents?: number;
    dropoutRate?: number;
    failureRate?: number;
    averageGrade?: number;
  }
  ```
- **Retorno**: `{ success: true }`

#### `cohorts.delete`
- **Tipo**: Mutation (público)
- **Descrição**: Remove uma turma
- **Parâmetros**:
  ```typescript
  { id: number }
  ```
- **Retorno**: `{ success: true }`

### 4. Criteria Router (`criteria.*`)

Gerencia critérios de avaliação.

#### `criteria.list`
- **Tipo**: Query (público)
- **Descrição**: Lista critérios de um curso
- **Parâmetros**:
  ```typescript
  { courseId: number }
  ```
- **Retorno**: Array de critérios
  ```typescript
  Array<{
    id: number;
    courseId: number;
    name: string;
    weight: number;           // Peso do critério (0-1)
    isMinimize: boolean;      // true = minimizar, false = maximizar
    createdAt: Date;
  }>
  ```

#### `criteria.updateWeights`
- **Tipo**: Mutation (público)
- **Descrição**: Atualiza pesos dos critérios (método AHP)
- **Parâmetros**:
  ```typescript
  {
    courseId: number;
    weights: {
      dropoutRate: number;    // Peso da taxa de evasão
      failureRate: number;    // Peso da taxa de reprovação
      averageGrade: number;   // Peso da nota média
    }
  }
  ```
- **Retorno**: `{ success: true }`

### 5. Analyses Router (`analyses.*`)

Gerencia execução e resultados de análises MCDM.

#### `analyses.list`
- **Tipo**: Query (público)
- **Descrição**: Lista análises de um curso
- **Parâmetros**:
  ```typescript
  { courseId: number }
  ```
- **Retorno**: Array de análises
  ```typescript
  Array<{
    id: number;
    courseId: number;
    name: string;
    weightingMethod: 'CRITIC' | 'AHP' | 'HYBRID';
    hybridAlpha?: number;     // Apenas para método HYBRID (0-1)
    createdAt: Date;
  }>
  ```

#### `analyses.run`
- **Tipo**: Mutation (público)
- **Descrição**: Executa uma nova análise MCDM
- **Parâmetros**:
  ```typescript
  {
    courseId: number;
    name?: string;                                    // Nome da análise (opcional)
    weightingMethod: 'CRITIC' | 'AHP' | 'HYBRID';
    hybridAlpha?: number;                             // Obrigatório se método = HYBRID (0-1)
  }
  ```
- **Processo**:
  1. Busca todas as turmas do curso
  2. Calcula pesos usando o método especificado
  3. Executa TOPSIS e PROMETHEE II
  4. Classifica turmas por nível de risco
  5. Salva resultados no banco
- **Retorno**: ID da análise criada
  ```typescript
  { id: number }
  ```

#### `analyses.getById`
- **Tipo**: Query (público)
- **Descrição**: Busca uma análise por ID
- **Parâmetros**:
  ```typescript
  { id: number }
  ```
- **Retorno**: Análise completa ou null
  ```typescript
  {
    id: number;
    courseId: number;
    name: string;
    weightingMethod: 'CRITIC' | 'AHP' | 'HYBRID';
    hybridAlpha?: number;
    createdAt: Date;
  } | null
  ```

### 6. Results Router (`results.*`)

Gerencia resultados de análises.

#### `results.getByAnalysis`
- **Tipo**: Query (público)
- **Descrição**: Busca resultados de uma análise
- **Parâmetros**:
  ```typescript
  { analysisId: number }
  ```
- **Retorno**: Array de resultados com dados das turmas
  ```typescript
  Array<{
    id: number;
    analysisId: number;
    cohortId: number;
    cohortName: string;        // Nome da turma
    topsisScore: number;       // Coeficiente TOPSIS (0-1)
    topsisRank: number;        // Posição no ranking TOPSIS (1-N)
    prometheeScore: number;    // Fluxo líquido PROMETHEE
    prometheeRank: number;     // Posição no ranking PROMETHEE (1-N)
    riskLevel: 'low' | 'moderate' | 'high';
    createdAt: Date;
  }>
  ```

#### `results.getSummary`
- **Tipo**: Query (público)
- **Descrição**: Resumo estatístico dos resultados
- **Parâmetros**:
  ```typescript
  { analysisId: number }
  ```
- **Retorno**: Estatísticas agregadas
  ```typescript
  {
    totalCohorts: number;
    lowRisk: number;
    moderateRisk: number;
    highRisk: number;
    averageTopsisScore: number;
    averagePrometheeScore: number;
  }
  ```

## Exemplos de Uso (Frontend)

### Listar Cursos

```typescript
import { trpc } from '@/lib/trpc';

function CourseList() {
  const { data: courses, isLoading } = trpc.courses.list.useQuery();
  
  if (isLoading) return <div>Carregando...</div>;
  
  return (
    <ul>
      {courses?.map(course => (
        <li key={course.id}>{course.name} - {course.institution}</li>
      ))}
    </ul>
  );
}
```

### Criar Turma

```typescript
import { trpc } from '@/lib/trpc';

function CreateCohort() {
  const createMutation = trpc.cohorts.create.useMutation();
  
  const handleSubmit = async (data) => {
    const result = await createMutation.mutateAsync({
      courseId: 1,
      name: "2025",
      year: 2025,
      initialStudents: 60,
      currentStudents: 57,
      dropoutRate: 5.0,
      failureRate: 10.3,
      averageGrade: 8.2,
    });
    
    console.log('Turma criada com ID:', result.id);
  };
  
  return <form onSubmit={handleSubmit}>...</form>;
}
```

### Executar Análise MCDM

```typescript
import { trpc } from '@/lib/trpc';
import { useNavigate } from 'wouter';

function RunAnalysis() {
  const navigate = useNavigate();
  const runMutation = trpc.analyses.run.useMutation();
  
  const handleRun = async () => {
    const result = await runMutation.mutateAsync({
      courseId: 1,
      weightingMethod: 'HYBRID',
      hybridAlpha: 0.5,  // 50% CRITIC + 50% AHP
    });
    
    // Redireciona para página de resultados
    navigate(`/resultados?analysisId=${result.id}`);
  };
  
  return <button onClick={handleRun}>Executar Análise</button>;
}
```

### Visualizar Resultados

```typescript
import { trpc } from '@/lib/trpc';

function Results({ analysisId }: { analysisId: number }) {
  const { data: results } = trpc.results.getByAnalysis.useQuery({ analysisId });
  const { data: summary } = trpc.results.getSummary.useQuery({ analysisId });
  
  return (
    <div>
      <h2>Resumo</h2>
      <p>Total de turmas: {summary?.totalCohorts}</p>
      <p>Risco baixo: {summary?.lowRisk}</p>
      <p>Risco alto: {summary?.highRisk}</p>
      
      <h2>Rankings</h2>
      <table>
        <thead>
          <tr>
            <th>Turma</th>
            <th>TOPSIS</th>
            <th>PROMETHEE</th>
            <th>Risco</th>
          </tr>
        </thead>
        <tbody>
          {results?.map(r => (
            <tr key={r.id}>
              <td>{r.cohortName}</td>
              <td>#{r.topsisRank} ({r.topsisScore.toFixed(4)})</td>
              <td>#{r.prometheeRank} ({r.prometheeScore.toFixed(4)})</td>
              <td>{r.riskLevel}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
```

## Algoritmos MCDM

Os algoritmos estão implementados no arquivo `server/mcdm.ts` e são chamados internamente pelo procedimento `analyses.run`.

### CRITIC (Objective Weighting)

```typescript
function calculateCRITICWeights(data: number[][]): number[]
```

Calcula pesos objetivos baseados em:
- Desvio padrão de cada critério (contraste)
- Correlação entre critérios (conflito)

### AHP (Subjective Weighting)

```typescript
function calculateAHPWeights(comparisonMatrix: number[][]): number[]
```

Calcula pesos subjetivos através de:
- Matriz de comparação pareada
- Autovetor principal
- Validação de consistência (CR < 0.10)

### Hybrid Weighting

```typescript
function calculateHybridWeights(
  criticWeights: number[],
  ahpWeights: number[],
  alpha: number
): number[]
```

Combina pesos CRITIC e AHP:
```
w_hybrid = α × w_CRITIC + (1 - α) × w_AHP
```

### TOPSIS

```typescript
function calculateTOPSIS(
  data: number[][],
  weights: number[],
  isMinimize: boolean[]
): { scores: number[], ranks: number[] }
```

Etapas:
1. Normalização da matriz de decisão
2. Cálculo da matriz ponderada
3. Identificação das soluções ideais (PIS e NIS)
4. Cálculo das distâncias euclidianas
5. Cálculo do coeficiente de proximidade

### PROMETHEE II

```typescript
function calculatePROMETHEE(
  data: number[][],
  weights: number[],
  isMinimize: boolean[]
): { scores: number[], ranks: number[] }
```

Etapas:
1. Cálculo de preferências pareadas
2. Cálculo de fluxos positivos (Φ⁺)
3. Cálculo de fluxos negativos (Φ⁻)
4. Cálculo de fluxo líquido (Φ = Φ⁺ - Φ⁻)

## Classificação de Risco

Turmas são classificadas em três níveis baseado no score TOPSIS:

```typescript
function classifyRisk(topsisScore: number): 'low' | 'moderate' | 'high' {
  if (topsisScore >= 0.6) return 'low';
  if (topsisScore >= 0.4) return 'moderate';
  return 'high';
}
```

- **Risco Baixo**: TOPSIS ≥ 0.6
- **Risco Moderado**: 0.4 ≤ TOPSIS < 0.6
- **Risco Alto**: TOPSIS < 0.4

## Tratamento de Erros

Todos os procedimentos podem lançar erros tRPC com códigos específicos:

- `BAD_REQUEST`: Parâmetros inválidos
- `NOT_FOUND`: Recurso não encontrado
- `UNAUTHORIZED`: Autenticação necessária
- `FORBIDDEN`: Permissões insuficientes
- `INTERNAL_SERVER_ERROR`: Erro no servidor

Exemplo de tratamento no frontend:

```typescript
const mutation = trpc.cohorts.create.useMutation({
  onError: (error) => {
    if (error.data?.code === 'BAD_REQUEST') {
      alert('Dados inválidos');
    } else {
      alert('Erro ao criar turma');
    }
  },
});
```

## Rate Limiting

Atualmente não há rate limiting implementado. Para ambientes de produção, recomenda-se adicionar middleware de rate limiting usando bibliotecas como `express-rate-limit`.

## Versionamento

A API segue versionamento semântico. Mudanças breaking são comunicadas através de:
- Major version bump (ex: v1 → v2)
- Changelog detalhado
- Período de depreciação de 6 meses

## Suporte

Para dúvidas sobre a API:
- Abra uma issue no GitHub
- Consulte os testes em `server/*.test.ts`
- Entre em contato: armando.santos@itec.ufpa.br
