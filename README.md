# Dashboard MCDM - Avaliação de Risco de Evasão Acadêmica

Sistema web interativo para avaliação multicritério do risco de evasão e atraso na aprendizagem em cursos de ensino superior, utilizando métodos de tomada de decisão multicritério (MCDM).

## 📋 Sobre o Projeto

Este dashboard implementa uma metodologia híbrida que combina análise objetiva baseada em dados (método CRITIC) com julgamento especializado subjetivo (método AHP) para avaliar o risco de evasão em turmas acadêmicas. O sistema aplica dois métodos de ranqueamento consolidados -- TOPSIS e PROMETHEE II -- para classificar turmas segundo seu nível de risco.

O projeto foi desenvolvido como parte da pesquisa de doutorado em Engenharia Elétrica na Universidade Federal do Pará (UFPA), aplicado inicialmente ao curso de Engenharia de Software da Universidade do Estado do Pará (UEPA), campus Redenção.

### Principais Funcionalidades

- ✅ **Gestão de Cursos e Turmas**: Cadastro e gerenciamento de dados acadêmicos
- ✅ **Importação de Dados**: Suporte a planilhas Excel padronizadas
- ✅ **Três Métodos de Ponderação**: CRITIC (objetivo), AHP (subjetivo) e Híbrido
- ✅ **Dois Algoritmos de Ranqueamento**: TOPSIS e PROMETHEE II
- ✅ **Visualizações Interativas**: Gráficos de ranking e convergência de métodos
- ✅ **Sistema de Alertas**: Classificação visual de risco (baixo/moderado/alto)
- ✅ **Histórico de Análises**: Armazenamento e comparação de resultados ao longo do tempo
- ✅ **Exportação de Relatórios**: Geração de relatórios para apresentação a stakeholders

## 🚀 Tecnologias Utilizadas

### Backend
- **Node.js 22** com TypeScript
- **Express 4** para gerenciamento de rotas HTTP
- **tRPC 11** para comunicação type-safe cliente-servidor
- **Drizzle ORM** para acesso ao banco de dados
- **MySQL/TiDB** como banco de dados relacional

### Frontend
- **React 19** com TypeScript
- **Tailwind CSS 4** para estilização
- **shadcn/ui** para componentes de interface
- **Recharts** para visualizações de dados
- **TanStack Query** para gerenciamento de estado

### Infraestrutura
- **OAuth 2.0** para autenticação
- **Vite** para build e desenvolvimento
- **Vitest** para testes unitários

## 📦 Instalação

### Pré-requisitos

- Node.js 22 ou superior
- pnpm 10 ou superior
- MySQL 8.0 ou superior (ou TiDB compatível)

### Passos de Instalação

1. Clone o repositório:
```bash
git clone https://github.com/seu-usuario/mcdm-dashboard.git
cd mcdm-dashboard
```

2. Instale as dependências:
```bash
pnpm install
```

3. Configure as variáveis de ambiente:
```bash
cp .env.example .env
```

Edite o arquivo `.env` e configure:
- `DATABASE_URL`: String de conexão do MySQL
- `JWT_SECRET`: Chave secreta para assinatura de tokens
- Outras variáveis conforme necessário (veja `.env.example`)

4. Execute as migrações do banco de dados:
```bash
pnpm db:push
```

5. (Opcional) Popule o banco com dados de exemplo:
```bash
node seed-database.mjs
```

6. Inicie o servidor de desenvolvimento:
```bash
pnpm dev
```

O dashboard estará disponível em `http://localhost:3000`

## 📊 Formato de Entrada de Dados

O sistema aceita dados em formato Excel (.xlsx) seguindo a estrutura padronizada abaixo. Cada linha representa uma turma:

| Coluna | Tipo | Descrição | Exemplo |
|--------|------|-----------|---------|
| **Turma** | Texto | Identificador único da turma | "2020", "2021", "Turma A" |
| **Alunos Iniciais** | Número | Quantidade de alunos matriculados inicialmente | 50 |
| **Alunos Atuais** | Número | Quantidade de alunos ativos no momento | 46 |
| **Taxa de Evasão (%)** | Número | Percentual de alunos que abandonaram | 8.0 |
| **Taxa de Reprovação (%)** | Número | Percentual de reprovações/abandonos em disciplinas | 15.5 |
| **Nota Média** | Número | Média aritmética das notas (escala 0-10) | 7.2 |

### Exemplo de Planilha

Veja o arquivo `exemplo_dados.xlsx` na raiz do projeto para um exemplo completo.

### Validações Automáticas

O sistema valida automaticamente:
- Consistência entre Alunos Iniciais, Alunos Atuais e Taxa de Evasão
- Valores dentro dos intervalos esperados (0-100% para taxas, 0-10 para notas)
- Unicidade dos identificadores de turma
- Presença de todos os campos obrigatórios

## 🎯 Como Usar

### 1. Cadastrar um Curso

Acesse "Visualizar Turmas" e clique em "Novo Curso". Preencha:
- Nome do curso (ex: "Engenharia de Software")
- Instituição (ex: "UEPA - Campus Redenção")
- Período de análise (ex: "2020-2025")

### 2. Importar Dados das Turmas

Prepare uma planilha Excel seguindo o formato descrito acima e importe através da interface. Alternativamente, cadastre turmas manualmente.

### 3. Configurar e Executar Análise

Acesse "Executar Análise MCDM" e configure:

**Método de Ponderação:**
- **CRITIC**: Pesos calculados objetivamente com base na variabilidade e correlação dos dados
- **AHP**: Pesos definidos subjetivamente por especialistas através de comparações pareadas
- **Híbrido**: Combinação ajustável de CRITIC e AHP através do parâmetro α (0 = 100% AHP, 1 = 100% CRITIC)

**Algoritmos de Ranqueamento:**
- **TOPSIS**: Classifica alternativas por proximidade à solução ideal
- **PROMETHEE II**: Classifica por fluxo líquido de preferências

Clique em "Executar Análise" para processar os dados.

### 4. Visualizar Resultados

Os resultados incluem:
- **Tabelas de Ranking**: Posição, score e nível de risco de cada turma
- **Gráfico de Ranking TOPSIS**: Barras horizontais mostrando coeficientes de proximidade
- **Gráfico de Convergência**: Comparação entre rankings TOPSIS e PROMETHEE II
- **Resumo de Risco**: Distribuição das turmas por nível de risco (baixo/moderado/alto)
- **Badges Coloridos**: Indicadores visuais de risco (🟢 verde = baixo, 🟡 amarelo = moderado, 🔴 vermelho = alto)

## 🔬 Fundamentos Teóricos

### Método CRITIC (Objective Weighting)

O método CRITIC (CRiteria Importance Through Intercriteria Correlation) determina pesos objetivos considerando:
- **Contraste**: Medido pelo desvio padrão de cada critério
- **Conflito**: Medido pela correlação entre critérios

Critérios com maior variabilidade e menor correlação com outros recebem pesos maiores.

### Método AHP (Subjective Weighting)

O Processo Analítico Hierárquico (AHP) utiliza comparações pareadas entre critérios usando a escala de Saaty (1-9). Especialistas indicam a importância relativa de cada par de critérios, e o sistema calcula os pesos através do autovetor principal da matriz de comparação.

### Ponderação Híbrida

Combina pesos objetivos (CRITIC) e subjetivos (AHP) através da fórmula:

```
w_híbrido = α × w_CRITIC + (1 - α) × w_AHP
```

Onde α ∈ [0, 1] é ajustável via interface gráfica.

### TOPSIS

Classifica alternativas calculando:
1. Distância euclidiana à solução ideal positiva (melhor valor em cada critério)
2. Distância euclidiana à solução ideal negativa (pior valor em cada critério)
3. Coeficiente de proximidade: C = d⁻ / (d⁺ + d⁻)

Alternativas com maior coeficiente são preferidas.

### PROMETHEE II

Classifica alternativas através de:
1. Funções de preferência que quantificam a preferência entre pares de alternativas
2. Fluxos de preferência positivos (Φ⁺) e negativos (Φ⁻)
3. Fluxo líquido: Φ = Φ⁺ - Φ⁻

Alternativas com maior fluxo líquido são preferidas.

## 📈 Interpretação dos Resultados

### Níveis de Risco

O sistema classifica turmas em três níveis:

- **🟢 Risco Baixo**: Turmas com bom desempenho acadêmico e baixa evasão. Requerem monitoramento de rotina.
- **🟡 Risco Moderado**: Turmas com indicadores intermediários. Requerem atenção e possíveis intervenções preventivas.
- **🔴 Risco Alto**: Turmas com indicadores críticos. Requerem intervenção imediata e alocação prioritária de recursos.

### Convergência entre Métodos

Compare os rankings TOPSIS e PROMETHEE II:
- **Alta convergência**: Ambos os métodos concordam sobre quais turmas têm maior/menor risco
- **Divergência**: Métodos discordam, indicando que diferentes aspectos (proximidade vs. preferência) levam a conclusões distintas

Divergências não são necessariamente problemáticas -- elas revelam nuances na avaliação que podem ser exploradas pelos gestores.

## 🛠️ Desenvolvimento

### Estrutura do Projeto

```
mcdm_dashboard/
├── client/                 # Frontend React
│   ├── src/
│   │   ├── pages/         # Páginas da aplicação
│   │   ├── components/    # Componentes reutilizáveis
│   │   └── lib/           # Utilitários e configurações
│   └── public/            # Arquivos estáticos
├── server/                # Backend Node.js
│   ├── _core/             # Infraestrutura (OAuth, contexto, etc.)
│   ├── routers.ts         # Procedimentos tRPC
│   ├── db.ts              # Funções de acesso ao banco
│   └── mcdm.ts            # Implementação dos algoritmos MCDM
├── drizzle/               # Esquema e migrações do banco
│   └── schema.ts
├── shared/                # Tipos e constantes compartilhados
└── package.json
```

### Executar Testes

```bash
pnpm test
```

### Build para Produção

```bash
pnpm build
pnpm start
```

## 📝 Citação

Se você utilizar este dashboard em sua pesquisa, por favor cite:

```bibtex
@article{santos2025mcdm,
  title={Uma Abordagem Multicritério para Avaliação do Risco de Atraso na Aprendizagem e Evasão no Ensino Superior: Um Estudo de Caso em Engenharia de Software},
  author={Santos, Armando José de Sá},
  journal={Programa de Pós-Graduação em Engenharia Elétrica},
  year={2025},
  institution={Universidade Federal do Pará}
}
```

## 🤝 Contribuindo

Contribuições são bem-vindas! Para contribuir:

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/NovaFuncionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/NovaFuncionalidade`)
5. Abra um Pull Request

## 👨‍💻 Autor

**Armando José de Sá Santos**
- Email: armando.santos@itec.ufpa.br
- Instituição: Universidade Federal do Pará (UFPA)
- Programa: Doutorado em Engenharia Elétrica (PPGEE)

## 🙏 Agradecimentos

- Universidade Federal do Pará (UFPA)
- Universidade do Estado do Pará (UEPA) - Campus Redenção
- Coordenação do curso de Engenharia de Software da UEPA
- Professores e alunos que contribuíram com dados e feedback

## 📚 Referências

- Saaty, T. L. (1980). The Analytic Hierarchy Process. McGraw-Hill.
- Diakoulaki, D., Mavrotas, G., & Papayannakis, L. (1995). Determining objective weights in multiple criteria problems: The CRITIC method. Computers & Operations Research, 22(7), 763-770.
- Hwang, C. L., & Yoon, K. (1981). Multiple Attribute Decision Making: Methods and Applications. Springer-Verlag.
- Brans, J. P., & Vincke, P. (1985). A Preference Ranking Organisation Method. Management Science, 31(6), 647-656.
