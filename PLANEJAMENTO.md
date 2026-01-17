# Planejamento - Shortcut Creator para Ubuntu 24
# Status: COMPLETO (v1.0)

## USE CASES PRINCIPAIS (Status: ✅ Implementado)

### UC1: Visualizar Desktop Atual
**Status:** ✅ Completo
**Ator:** Usuário  
**Fluxo:**
1. Sistema varre o diretório Desktop.
2. Exibe lista com Ícone (miniatura real), Nome, Tipo e Comando/URL.
3. Se o comando estiver envolto em wrappers do sistema (`/bin/sh -c`), exibe apenas o comando "limpo".

---

### UC2: Criar Shortcut de Aplicativo/Comando
**Status:** ✅ Completo
**Ator:** Usuário  
**Fluxo:**
1. Usuário clica em "Adicionar Shortcut" ou tecla de atalho.
2. Preenche Nome e Comando.
3. Pode clicar em "Buscar" para selecionar ícone de uma lista de aplicativos instalados.
4. Ao salvar:
   - Se for comando simples, o sistema engloba em `/bin/sh -c "CMD"` para garantir compatibilidade com GNOME e evitar erro "Allow Launching" / "Broken Desktop File".
   - Define permissão `+x` (executável).

---

### UC3: Criar Shortcut de URL
**Status:** ✅ Completo
**Ator:** Usuário  
**Fluxo:**
1. Usuário seleciona checkbox "Criar atalho para site/URL?".
2. Preenche URL (ex: `https://google.com`).
3. Ao salvar:
   - Cria um arquivo `.desktop` do tipo `Application` (Truque para GNOME aceitar ícone e execução).
   - Executa `xdg-open URL`.
   - Salva metadados `X-Shortcut-Type=Link` para identificação futura.

---

### UC4: Editar Shortcut Existente
**Status:** ✅ Completo
**Interface:** Duplo-clique na lista ou botão "Editar".
**Fluxo:**
1. Carrega dados. Remove visualmente wrappers técnicos (`/bin/sh`, `xdg-open`) para o usuário ver apenas o que importa.
2. Se usuário renomear, o sistema remove o arquivo antigo e cria um novo.
3. Mantém ícone e outras propriedades.

---

### UC5: Remover Shortcut
**Status:** ✅ Completo
**Interface:** Botão "Remover" ou tecla `Delete`.
**Funcionalidade:**
- Suporta seleção múltipla (Delete em massa).
- Exige confirmação "Sim/Não".

---

### UC6: Testar Shortcut (Extra)
**Status:** ✅ Completo
**Funcionalidade:**
- Botão "Testar" executa o comando ou abre a URL imediatamente.
- Útil para validar se o comando `pkill` ou URL estão corretos antes de salvar.

---

### UC7: Duplicar Shortcut
**Status:** ✅ Completo
**Interface:** Botão "Duplicar".
**Funcionalidade:**
- Cria uma cópia exata do atalho selecionado.
- Renomeia automaticamente para `Nome (2)`, `Nome (3)`, etc.
- Se duplicar `Nome (2)`, detecta e cria `Nome (3)` (não `Nome (2) (2)`).

---

## DETALHES TÉCNICOS IMPLEMENTADOS

### 1. Compatibilidade GNOME (O Grande Desafio)
O GNOME moderno é extremamente restritivo com arquivos `.desktop`.
- **Problema:** Comandos relativos (`code`, `firefox`) são marcados como inseguros/quebrados.
- **Solução:** `DesktopManager` cria wrappers absolutos: `/bin/sh -c "comando"`. O `/bin/sh` é confiável e absoluto, e ele se encarrega de achar o programa no PATH do usuário.

- **Problema:** Atalhos `Type=Link` muitas vezes não abrem ou perdem o ícone.
- **Solução:** O software cria todos como `Type=Application` executando `xdg-open` explicitamente.

### 2. Ícones e Mídia
- **Biblioteca:** `Pillow` (PIL) usada para carregar e redimensionar ícones.
- **Cache:** `IconLoader` mantém cache em memória para performance da lista.
- **Busca:** `IconManager` varre `/usr/share/applications` para achar ícones de apps instalados e permitir que o usuário os escolha visualmente.

### 3. Dockerização
- **Imagem:** Python 3.11 Slim + Dependências de UI (`tk`, `xdg-utils`).
- **Integração:**
  - Volume do Desktop montado em `/tmp/Desktop` (mapeado para o host).
  - Volumes de sistema (`/usr/share/...`) montados como Read-Only para ler ícones do host.
  - Execução com `--user UID:GID` para que os arquivos criados pertençam ao usuário real, não ao root.

## HISTÓRICO DE VERSÕES

### v0.1 - MVP Básico
- Tkinter simples, listagem em texto.

### v0.5 - Docker e Ícones
- Integração Visual com ícones.
- Renderização correta no Treeview.

### v1.0 - Release Final (Atual)
- Correção de bugs críticos de "Broken Desktop File".
- Suporte a edição robusta (sem duplicação de wrappers).
- Atalhos de teclado (Esc, Delete, Enter/Duplo-clique).
- Botão de Teste.
- Seletor de Ícones visual.

**Tarefas:**
1. ✅ Configurar ambiente Python
2. ✅ Criar interface gráfica básica (janela principal)
3. ✅ Implementar formulário de criação:
   - Campo: Nome
   - Campo: Tipo (Comando ou URL)
   - Campo: Comando/URL
   - Botão: Criar
4. ✅ Implementar função de criação de arquivo `.desktop`
5. ✅ Validação básica de campos obrigatórios
6. ✅ Teste manual de criação de shortcut

**Entregáveis:**
- Aplicativo funcional que cria shortcuts no desktop
- Interface gráfica simples mas funcional

---

### Fase 2: Visualização e Gerenciamento
**Objetivo:** Adicionar capacidade de visualizar e gerenciar shortcuts existentes

**Tarefas:**
1. ✅ Implementar leitura de arquivos `.desktop` do diretório Desktop
2. ✅ Criar lista visual de shortcuts existentes
3. ✅ Implementar funcionalidade de edição
4. ✅ Implementar funcionalidade de remoção
5. ✅ Atualizar lista após criar/editar/remover

**Entregáveis:**
- Lista de shortcuts do desktop
- Capacidade de editar e remover shortcuts

---

### Fase 3: Melhorias e Polimento
**Objetivo:** Melhorar experiência do usuário e robustez

**Tarefas:**
1. ✅ Adicionar seleção de ícones
2. ✅ Validação de URL
3. ✅ Validação de comandos
4. ✅ Mensagens de erro/sucesso mais claras
5. ✅ Melhorar layout e design da interface
6. ✅ Adicionar preview do shortcut antes de criar
7. ✅ Tratamento de erros mais robusto

**Entregáveis:**
- Aplicativo completo e polido
- Interface mais intuitiva e bonita

---

## TECNOLOGIAS SUGERIDAS

### ✅ Python - Recomendado!

Python é uma excelente escolha para este projeto pelas seguintes razões:

#### Vantagens:
- ✅ **Simplicidade:** Sintaxe clara e fácil de aprender
- ✅ **Bibliotecas GUI:** Várias opções disponíveis
- ✅ **Manipulação de arquivos:** Fácil trabalhar com arquivos `.desktop`
- ✅ **Cross-platform:** Funciona em Linux, mas pode ser adaptado
- ✅ **Comunidade:** Grande suporte e documentação

#### Bibliotecas Sugeridas:

1. **tkinter** (Recomendado para MVP)
   - ✅ Já vem instalado com Python
   - ✅ Simples de usar
   - ✅ Suficiente para este projeto
   - ❌ Interface mais básica

2. **PyQt5/PyQt6 ou PySide2/PySide6** (Alternativa mais moderna)
   - ✅ Interface mais moderna e bonita
   - ✅ Mais recursos visuais
   - ❌ Requer instalação adicional
   - ❌ Curva de aprendizado um pouco maior

3. **Bibliotecas auxiliares:**
   - `os`, `pathlib`: Manipulação de arquivos e diretórios
   - `subprocess`: Executar comandos (se necessário para testes)
   - `configparser`: Ler arquivos `.desktop` (opcional, pode fazer manualmente)

#### Estrutura de Arquivo `.desktop`:

Os shortcuts no Linux são arquivos `.desktop` com formato INI. Exemplo:

```ini
[Desktop Entry]
Version=1.0
Type=Application
Name=Meu Shortcut
Exec=/usr/bin/firefox
Icon=firefox
Terminal=false
```

Para URL:
```ini
[Desktop Entry]
Version=1.0
Type=Link
Name=Google
URL=https://www.google.com
Icon=text-html
```

#### Diretório Desktop no Ubuntu:
- Caminho padrão: `~/Desktop` ou `$HOME/Desktop`
- Variável de ambiente: `$XDG_DESKTOP_DIR` (pode ser diferente)

---

### Arquitetura Sugerida:

```
shortcutCreator/
├── main.py                 # Ponto de entrada
├── gui/
│   ├── __init__.py
│   ├── main_window.py      # Janela principal
│   └── shortcut_form.py    # Formulário de criação/edição
├── core/
│   ├── __init__.py
│   ├── desktop_manager.py  # Gerenciamento de arquivos .desktop
│   └── shortcut.py         # Modelo de dados do shortcut
├── utils/
│   ├── __init__.py
│   └── validators.py       # Validações (URL, comandos, etc)
├── requirements.txt
├── README.md
└── PLANEJAMENTO.md
```

---

### Próximos Passos:

1. **Decidir biblioteca GUI:** Recomendo começar com `tkinter` para MVP
2. **Criar estrutura de pastas**
3. **Implementar MVP (Fase 1)**
4. **Testar no Ubuntu 24**
5. **Iterar com melhorias**

---

## Observações Técnicas

### Arquivos `.desktop`:
- Devem ter permissão de execução: `chmod +x arquivo.desktop`
- Formato segue especificação [Desktop Entry](https://specifications.freedesktop.org/desktop-entry-spec/desktop-entry-spec-latest.html)
- Campos obrigatórios: `Type`, `Name`
- Para aplicativos: `Exec` é obrigatório
- Para links: `URL` é obrigatório

### Segurança:
- Validar comandos para evitar injeção
- Validar URLs para garantir formato correto
- Sanitizar nomes de arquivos

### Compatibilidade:
- Testar com diferentes ambientes de desktop (GNOME, KDE, XFCE)
- Verificar variáveis de ambiente para localização do Desktop
