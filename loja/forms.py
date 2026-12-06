from django import forms
from .models import Pedido


HORARIOS_RETIRADA = [
    ("Em 15 minutos (Expresso)", "Em 15 minutos (Expresso)"),
    ("Em 30 minutos", "Em 30 minutos"),
    ("Em 1 hora", "Em 1 hora"),
    ("Próxima fornada das 16h", "Próxima fornada das 16h"),
    ("Próxima fornada das 18h", "Próxima fornada das 18h"),
]


class CheckoutForm(forms.ModelForm):
    horario_retirada = forms.ChoiceField(
        choices=HORARIOS_RETIRADA,
        required=False,
        label="Janela de Retirada Expressa",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Pedido
        fields = [
            "cliente_nome",
            "cliente_telefone",
            "tipo_entrega",
            "horario_retirada",
            "endereco_entrega",
            "observacoes",
        ]
        widgets = {
            "cliente_nome": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ex.: Ana Souza"}
            ),
            "cliente_telefone": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "(61) 99999-0000"}
            ),
            "tipo_entrega": forms.RadioSelect(attrs={"class": "form-check-input"}),
            "endereco_entrega": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Rua, número, complemento e bairro (necessário apenas para Delivery)",
                }
            ),
            "observacoes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 2,
                    "placeholder": "Ex.: Pão francês mais moreninho, cortar o pão de forma...",
                }
            ),
        }

    def clean(self):
        cleaned = super().clean()
        tipo = cleaned.get("tipo_entrega")
        endereco = (cleaned.get("endereco_entrega") or "").strip()
        if tipo == "DELIVERY" and not endereco:
            self.add_error(
                "endereco_entrega",
                "Informe o endereço completo para entregas em domicílio.",
            )
        return cleaned
