# Shortcut Creator - GUI for Desktop Shortcuts (Ubuntu/Linux)

Aplicação gráfica para criar, gerenciar e testar atalhos `.desktop` no Ubuntu e outras distribuições Linux compatíveis com XDG (GNOME, XFCE, KDE, etc.).

Totalmente funcional via Docker, eliminando a necessidade de instalar dependências no host.

## 🚀 Funcionalidades Principais

### Gerenciamento de Atalhos
- **Visualizar**: Lista todos os atalhos `.desktop` do diretório Desktop do usuário.
- **Criar Apps**: Cria atalhos para comandos ou binários (ex: `code`, `pkill`, scripts python).
- **Criar Links**: Cria atalhos para páginas Web (ex: Google, YouTube) que abrem no navegador padrão.
- **Editar**: Interface completa para alterar nome, comando e ícone de atalhos existentes.
- **Duplicar**: Cria uma cópia do atalho com sufixo numérico automático (`Nome (2)`, `Nome (3)`, etc.).
- **Remover**: Deletar um ou múltiplos atalhos selecionados.
- **Testar**: Botão para executar o comando ou abrir a URL diretamente da interface para validação.

### Recursos Avançados de GUI
- **Ícones Reais**: Exibe os ícones reais dos aplicativos na lista, buscando em `/usr/share/icons` e temas do sistema.
- **Seletor de Ícones**: Janela de busca para encontrar ícones de todos os aplicativos instalados no sistema.
- **UX**: 
  - Clique duplo para editar.
  - Tecla `Delete` para remover.
  - Tecla `Esc` para fechar janelas.
  - Confirmação de segurança para exclusões.

### 🔧 Compatibilidade Técnica (GNOME)
O software implementa workarounds inteligentes para contornar restrições de segurança estritas do GNOME modernos:

1.  **Execução Segura (`/bin/sh` Wrapper)**
    - O GNOME bloqueia atalhos cujo `Exec` não seja um caminho absoluto.
    - O software detecta comandos simples (ex: `pkill -f ...`) e os envolve automaticamente em `/bin/sh -c "pkill -f ..."`.
    - Isso garante que o atalho seja válido "funcione de primeira", sem quebrar ou ficar bloqueado como "Broken Desktop File".
    - Ao editar, o wrapper é removido visualmente para facilitar a leitura.
2.  **Links Web como Apps**
    - Atalhos `Type=Link` são frequentemente bloqueados ou mal interpretados.
    - O software cria Links Web como `Type=Application` que executam `xdg-open URL`. 
    - Metadados ocultos (`X-Shortcut-Type=Link`) são salvos para que a interface continue reconhecendo e editando como Link.

---

## 📦 Como Usar (Via Docker - Recomendado)

Não é necessário instalar Python ou Tkinter no seu sistema. Apenas Docker.

### 1. Rodar a Aplicação
Execute o comando abaixo na raiz do projeto:

```bash
make docker-run
```

Isso fará automaticamente:
1.  Build da imagem Docker (instalando `python3-tk`, `Pillow`, `xdg-utils`).
2.  Configuração de permissões do servidor X11 (para janela gráfica aparecer).
3.  Montagem de volumes:
    - Seu diretório `Desktop` (para ler/gravar atalhos).
    - `/usr/share/applications` e `/usr/share/icons` (para ler ícones e apps do sistema).
4.  Execução da aplicação como seu usuário atual (evitando problemas de permissão de arquivo).

### 2. Comandos do Makefile
- `make docker-run`: Constrói e executa no Docker.
- `make build-linux`: Gera um executável standalone (`dist/ShortcutCreator`) sem dependências.
- `make run`: Executa localmente (exige `python3-tk` e `pip install Pillow` no host).
- `make clean`: Limpa arquivos temporários.

### 3. Executável Nativo
Após rodar `make build-linux`, você terá um binário em `dist/ShortcutCreator`.
Para executar:
```bash
./dist/ShortcutCreator
```
> **Nota:** Clique duplo no Nautilus pode não funcionar por segurança do GNOME. Use o terminal ou crie um atalho `.desktop` para ele.

## 🛠 Desenvolvimento e Estrutura

### Dependências
- **Python 3.11+**
- **Tkinter**: Interface Gráfica.
- **Pillow (PIL)**: Processamento e renderização de ícones.
- **xdg-utils**: Para `xdg-open` em links.

### Estrutura de Arquivos

```
shortcutCreator/
├── main.py                 # Ponto de entrada
├── gui/
│   ├── main_window.py      # Janela Principal (Lista, Botões)
│   ├── shortcut_form.py    # Formulário Criar/Editar (Modal)
│   └── icon_selector.py    # Seletor de Ícones (Modal)
├── core/
│   ├── desktop_manager.py  # Regras de Negócio (.desktop, Wrappers)
│   ├── icon_manager.py     # Busca de ícones no sistema
│   └── shortcut.py         # Dataclass (Model)
├── utils/
│   └── icon_loader.py      # Carregamento e Cache de Imagens (Pillow)
├── Dockerfile              # Ambiente isolado
├── Makefile                # Automação
└── README.md
```

## 📝 Planejamento e Roadmap
Consulte o arquivo `PLANEJAMENTO.md` para histórico de User Cases e decisões de design.
