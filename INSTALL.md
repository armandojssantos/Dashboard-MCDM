# Guia de Instalação - Dashboard MCDM

Este guia fornece instruções detalhadas para instalar e configurar o Dashboard MCDM em diferentes ambientes.

## Requisitos do Sistema

### Hardware Mínimo
- **CPU**: 2 cores
- **RAM**: 4 GB
- **Armazenamento**: 10 GB de espaço livre

### Hardware Recomendado
- **CPU**: 4+ cores
- **RAM**: 8+ GB
- **Armazenamento**: 20+ GB de espaço livre (SSD preferível)

### Software
- **Sistema Operacional**: Linux (Ubuntu 22.04+), macOS (12+), ou Windows 10/11
- **Node.js**: versão 22.x ou superior
- **pnpm**: versão 10.x ou superior
- **MySQL**: versão 8.0 ou superior (ou TiDB compatível)
- **Git**: para clonar o repositório

## Instalação Passo a Passo

### 1. Instalar Node.js

#### Linux (Ubuntu/Debian)
```bash
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt-get install -y nodejs
```

#### macOS
```bash
brew install node@22
```

#### Windows
Baixe o instalador em [nodejs.org](https://nodejs.org/) e execute.

Verifique a instalação:
```bash
node --version  # Deve mostrar v22.x.x
```

### 2. Instalar pnpm

```bash
npm install -g pnpm
```

Verifique a instalação:
```bash
pnpm --version  # Deve mostrar 10.x.x
```

### 3. Instalar MySQL

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install mysql-server
sudo mysql_secure_installation
```

#### macOS
```bash
brew install mysql
brew services start mysql
```

#### Windows
Baixe o instalador em [mysql.com](https://dev.mysql.com/downloads/installer/) e execute.

### 4. Configurar o Banco de Dados

Conecte ao MySQL:
```bash
mysql -u root -p
```

Crie o banco de dados:
```sql
CREATE DATABASE mcdm_dashboard CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'mcdm_user'@'localhost' IDENTIFIED BY 'senha_segura_aqui';
GRANT ALL PRIVILEGES ON mcdm_dashboard.* TO 'mcdm_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 5. Clonar o Repositório

```bash
git clone https://github.com/seu-usuario/mcdm-dashboard.git
cd mcdm-dashboard
```

### 6. Instalar Dependências

```bash
pnpm install
```

Este comando pode levar alguns minutos para baixar e instalar todas as dependências.

### 7. Configurar Variáveis de Ambiente

Copie o arquivo de exemplo:
```bash
cp .env.example .env
```

Edite o arquivo `.env` com seu editor preferido:
```bash
nano .env  # ou vim, code, etc.
```

Configure as seguintes variáveis:

```env
# Banco de Dados
DATABASE_URL=mysql://mcdm_user:senha_segura_aqui@localhost:3306/mcdm_dashboard

# Segurança
JWT_SECRET=sua_chave_secreta_aleatoria_muito_longa_aqui

# OAuth (opcional - para autenticação)
OAUTH_SERVER_URL=https://seu-servidor-oauth.com
VITE_OAUTH_PORTAL_URL=https://seu-portal-oauth.com
VITE_APP_ID=seu_app_id

# Proprietário (opcional - primeiro usuário admin)
OWNER_OPEN_ID=seu_open_id
OWNER_NAME=Seu Nome
```

**Importante**: Gere uma chave JWT segura:
```bash
node -e "console.log(require('crypto').randomBytes(64).toString('hex'))"
```

### 8. Executar Migrações do Banco de Dados

```bash
pnpm db:push
```

Este comando cria todas as tabelas necessárias no banco de dados.

### 9. (Opcional) Popular com Dados de Exemplo

```bash
node seed-database.mjs
```

Este comando insere dados de exemplo das turmas de Engenharia de Software da UEPA.

### 10. Iniciar o Servidor de Desenvolvimento

```bash
pnpm dev
```

O dashboard estará disponível em:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:3000/api

Você deverá ver uma saída similar a:
```
[08:00:00] Server running on http://localhost:3000/
[08:00:00] [OAuth] Initialized with baseURL: https://api.manus.im
```

## Instalação para Produção

### 1. Build do Projeto

```bash
pnpm build
```

Este comando compila o frontend e o backend para produção.

### 2. Configurar Variáveis de Ambiente de Produção

Edite `.env` e ajuste:
```env
NODE_ENV=production
DATABASE_URL=mysql://usuario:senha@servidor-producao:3306/mcdm_dashboard
```

### 3. Iniciar o Servidor de Produção

```bash
pnpm start
```

### 4. (Recomendado) Usar um Gerenciador de Processos

#### PM2
```bash
npm install -g pm2
pm2 start dist/index.js --name mcdm-dashboard
pm2 save
pm2 startup
```

#### Systemd (Linux)
Crie o arquivo `/etc/systemd/system/mcdm-dashboard.service`:
```ini
[Unit]
Description=Dashboard MCDM
After=network.target mysql.service

[Service]
Type=simple
User=seu-usuario
WorkingDirectory=/caminho/para/mcdm-dashboard
ExecStart=/usr/bin/node dist/index.js
Restart=on-failure
Environment=NODE_ENV=production

[Install]
WantedBy=multi-user.target
```

Ative o serviço:
```bash
sudo systemctl enable mcdm-dashboard
sudo systemctl start mcdm-dashboard
sudo systemctl status mcdm-dashboard
```

### 5. Configurar Proxy Reverso (Nginx)

Instale o Nginx:
```bash
sudo apt-get install nginx
```

Crie o arquivo `/etc/nginx/sites-available/mcdm-dashboard`:
```nginx
server {
    listen 80;
    server_name seu-dominio.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Ative o site:
```bash
sudo ln -s /etc/nginx/sites-available/mcdm-dashboard /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 6. Configurar HTTPS (Let's Encrypt)

```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot --nginx -d seu-dominio.com
```

## Solução de Problemas

### Erro: "Cannot connect to database"

**Causa**: Credenciais incorretas ou MySQL não está rodando.

**Solução**:
1. Verifique se o MySQL está rodando: `sudo systemctl status mysql`
2. Teste a conexão: `mysql -u mcdm_user -p -h localhost mcdm_dashboard`
3. Verifique a `DATABASE_URL` no arquivo `.env`

### Erro: "Port 3000 already in use"

**Causa**: Outra aplicação está usando a porta 3000.

**Solução**:
1. Identifique o processo: `lsof -i :3000`
2. Mate o processo: `kill -9 <PID>`
3. Ou altere a porta no código (variável `PORT` no arquivo `server/_core/index.ts`)

### Erro: "Module not found"

**Causa**: Dependências não foram instaladas corretamente.

**Solução**:
```bash
rm -rf node_modules pnpm-lock.yaml
pnpm install
```

### Erro: "ECONNREFUSED" ao executar migrações

**Causa**: MySQL não está aceitando conexões.

**Solução**:
1. Verifique se o MySQL está rodando
2. Verifique o firewall: `sudo ufw allow 3306`
3. Configure o MySQL para aceitar conexões externas (se necessário)

### Performance Lenta

**Causas Possíveis**:
- Hardware insuficiente
- Banco de dados não otimizado
- Muitas análises armazenadas

**Soluções**:
1. Adicione índices ao banco de dados (já incluídos no schema)
2. Aumente a memória alocada ao Node.js: `NODE_OPTIONS="--max-old-space-size=4096" pnpm start`
3. Limpe análises antigas periodicamente

## Atualização

Para atualizar para uma nova versão:

```bash
git pull origin main
pnpm install
pnpm db:push  # Aplica novas migrações
pnpm build    # Se estiver em produção
pm2 restart mcdm-dashboard  # Se estiver usando PM2
```

## Backup do Banco de Dados

### Backup Manual
```bash
mysqldump -u mcdm_user -p mcdm_dashboard > backup_$(date +%Y%m%d).sql
```

### Backup Automático (Cron)
Adicione ao crontab (`crontab -e`):
```cron
0 2 * * * mysqldump -u mcdm_user -psenha mcdm_dashboard > /backups/mcdm_$(date +\%Y\%m\%d).sql
```

### Restaurar Backup
```bash
mysql -u mcdm_user -p mcdm_dashboard < backup_20250101.sql
```

## Suporte

Para problemas não cobertos neste guia:
1. Verifique as [Issues no GitHub](https://github.com/seu-usuario/mcdm-dashboard/issues)
2. Abra uma nova issue com detalhes do problema
3. Entre em contato: armando.santos@itec.ufpa.br
