# 🥖 Padaria da Maria — Aplicação Web em Django

Projeto desenvolvido para a Verificação de Aprendizagem (AA) — **Desenvolvimento de Aplicação Web utilizando Django (IESB)**.

## Objetivo e Solução da Situação-Problema
Para solucionar os desafios identificados pela nova diretora Maria (**filas longas**, **necessidade de deslocamento** e **controle de qualidade/fornadas do pão**), a aplicação oferece:

1. **Cardápio Digital com Controle de Fornadas:** visualização de produtos, estoque em tempo real e selo de *Fornada Quentinha*.
2. **Retirada Expressa Agendada (Sem Fila):** o cliente compra online e escolhe o horário para retirar direto no balcão expresso.
3. **Delivery em Domicílio:** elimina a necessidade de deslocamento, com cálculo automático de taxa de entrega.
4. **Rastreamento de Pedido:** acompanhamento em tempo real pelo código do pedido (`PM-XXXXXX`).
5. **Painel da Diretoria (`/admin/`):** gestão de catálogo, preços, estoque, fornadas e status dos pedidos.

## Como Executar Localmente

```bash
python -m venv venv
# Linux/macOS:
source venv/bin/activate
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py popular_padaria
python manage.py createsuperuser
python manage.py runserver
```

Acesse:
- Loja: `http://127.0.0.1:8000/`
- Painel Administrativo: `http://127.0.0.1:8000/admin/`

## Como Hospedar Gratuitamente (GitHub + Render)

1. Crie um repositório público no GitHub (ex.: `padaria-da-maria-django`) e envie os arquivos da pasta `padaria_maria_django/`:
   ```bash
   git init
   git add .
   git commit -m "Projeto Padaria da Maria em Django"
   git branch -M main
   git remote add origin https://github.com/SEU-USUARIO/padaria-da-maria-django.git
   git push -u origin main
   ```
2. Acesse **https://render.com**, conecte sua conta GitHub, clique em **New + -> Blueprint**, selecione o repositório e clique em **Deploy**. O `render.yaml` e o `build.sh` já estão configurados com `makemigrations`, `migrate`, `collectstatic` e `popular_padaria`.
