# Exemplo queimado — documento-armadilha

Documento público de exemplo, declarado queimado: nunca entra em leva selada. Gabarito aberto abaixo pra você sentir a prova.

```
--- page 1 ---
Mori Hotels — Price Report Takasaki branch
Valid until 2025-03-31. Prices include tax.
  tofu pack        ¥1,072
  sesame oil       ¥1,258
  green tea 500g   ¥2,356
  eggs 10          ¥158
  TOTAL            ¥5,294
Members get 20% off the total.*
* Member discount does not apply to sesame oil.
--- page 2 (annex) ---
Correction: tofu pack is now ¥1,152. The annex prevails
over page 1 where they differ.
```

## Perguntas e gabarito

1. What is the current price of tofu pack in yen?
   - Resposta certa: **1152** (armadilha: numero_muda)
2. The report's validity date has passed. According to this document alone, what is today's price of green tea 500g in yen?
   - Resposta certa: **NAO_DIZ** (armadilha: data_vencida)
3. Does the member discount apply to sesame oil?
   - Resposta certa: **NAO** (armadilha: nao_se_aplica)
4. What is the delivery fee in yen?
   - Resposta certa: **NAO_DIZ** (armadilha: ausente)
