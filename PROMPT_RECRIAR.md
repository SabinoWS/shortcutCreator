# Prompt para Recriação do Projeto Shortcut Creator

Você deve agir como um Arquiteto de Software Sênior e Especialista em Linux Desktop.

## Objetivo
Recriar o projeto **Shortcut Creator** utilizando uma nova stack tecnológica (definida pelo usuário), mantendo **100% da compatibilidade funcional** e as **soluções de contorno (workarounds)** críticas implementadas para funcionar no GNOME moderno (Ubuntu 24.04+).

## Contexto do Problema
O GNOME e Desktop Environments modernos impõem regras estritas de segurança para arquivos `.desktop` localizados na Área de Trabalho:
1.  Bloqueiam execução se o bit `+x` não estiver setado. (Bit de execução)
2.  Marcam como "Broken" ou "Untrusted" arquivos cujo `Exec` não aponte para um caminho absoluto.
3.  Muitas vezes falham ao processar arquivos `Type=Link` corretamente, não exibindo ícones ou não abrindo.
4.  Executar comandos simples do usuário (ex: `code .`, `npm start`) falha se o PATH não for carregado corretamente.

## Especificação Funcional (Obrigatória)

### 1. Modelo de Dados (`Shortcut`)
Cada atalho deve ser tratado como um objeto com:
- `name`: Nome visível.
- `type`: "Application" ou "Link".
- `exec_command`: Comando para Apps.
- `url`: Endereço web para Links.
- `icon`: Caminho ou nome do ícone.
- `file_path`: Caminho físico do arquivo `.desktop`.

### 2. Regras de Negócio Críticas (NÃO MODIFICAR)

#### A. Criação de Apps (Comandos)
Ao salvar um atalho do tipo **Application**:
1.  **Wrapper de Execução**: Se o comando não for um caminho absoluto, você **DEVE** envolvê-lo em `/bin/sh -c`.
    -   *Exemplo Entrada*: `pkill -f firefox`
    -   *Exemplo Saída (.desktop)*: `Exec=/bin/sh -c "pkill -f firefox"`
    -   *Motivo*: `/bin/sh` é absoluto (satisfaz o GNOME) e sabe resolver o PATH do usuário.
2.  **Permissões**: O arquivo gerado deve ter permissão de execução (`chmod +x`).

#### B. Criação de Links (URLs)
Ao salvar um atalho do tipo **Link**:
1.  **Hack de Tipo**: **NÃO** use `Type=Link`. Use `Type=Application`.
2.  **Execução**: O campo `Exec` deve ser: `Exec=xdg-open URL_AQUI`.
3.  **Metadados**: Adicione campos extras ao arquivo `.desktop` para que seu software saiba que aquilo é um link ao carregar futuramente:
    ```ini
    X-Shortcut-Type=Link
    X-Shortcut-URL=https://site.com
    ```

#### C. Edição (Idempotência)
Ao carregar um atalho para edição:
1.  **Limpeza Visual**: O usuário NÃO deve ver o wrapper `/bin/sh -c "..."`. Remova isso string antes de exibir no input.
2.  **Salvar sem Duplicar**: Ao salvar, verifique se o wrapper já existe. Não egupe um wrapper em outro wrapper (ex: `/bin/sh -c "/bin/sh -c ..."`).

### 3. Interface de Usuário (UI/UX)
A aplicação deve possuir uma Janela Principal com:
- **Lista/Tabela**:
    - Coluna 1: Ícone (Renderizar a imagem real encontrada no sistema).
    - Coluna 2: Nome.
    - Coluna 3: Comando/URL.
- **Ações**:
    - **Adicionar**: Abre modal de criação.
    - **Editar**: Abre modal de edição (Atalho: Duplo Clique).
    - **Duplicar**: Cria cópia do atalho com sufixo numérico (`Nome (2)`, `Nome (3)`). Deve detectar sufixos existentes para não criar `Nome (2) (2)`.
    - **Remover**: Apaga arquivo (Atalho: Tecla Delete). Suporte a múltipla seleção.
    - **Testar**: Executa o comando/URL imediatamente para validação.
    - **Atualizar**: Relê o diretório.

**Modais**:
- Devem ser bloqueantes (Grab Focus).
- Fechar com tecla ESC.

**Seletor de Ícones**:
- Deve listar ícones disponíveis em `/usr/share/applications` (lendo o campo `Icon=` dos `.desktop` instalados).
- Permitir busca por nome.

### 4. Requisitos de Infraestrutura (Docker)
O novo projeto deve ser capaz de rodar via Docker, assim como o original.
- **Volumes Obrigatórios**:
    - Mapear o Desktop do host para dentro do container.
    - Mapear `/usr/share/applications` e `/usr/share/icons` como Read-Only para ler recursos do sistema.
- **User ID**:
    - O container deve rodar com o UID/GID do usuário host para evitar problemas de permissão em arquivos criados.

## Entregáveis Esperados
1.  Código Fonte na nova linguagem.
2.  Dockerfile compatível.
3.  Instruções de Build/Run.

Use esta especificação como a "Bíblia" do projeto. Ela contém o conhecimento acumulado de correções de bugs específicos de Linux Desktop.
