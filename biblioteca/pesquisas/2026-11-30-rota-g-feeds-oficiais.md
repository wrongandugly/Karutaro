# Rota G — feeds/APIs oficiais das lojas de usados (2026-11-30)

**Pergunta:** Hard Off (Off Mall), Treasure Factory e 2nd STREET expõem o estoque por algum canal oficial de dados (feed de afiliado, API pública, loja espelho em marketplace)?

**Veredito: NÃO para estoque usado unitário — a porta G não existe por desenho, não por falta de procura.**

## Evidências
- **ValueCommerce 商品API existe** (`webservice.valuecommerce.ne.jp/productdb/search`, token + keyword/merchant) — mas o banco de produtos é alimentado por ECs que cadastram **produtos de catálogo repetíveis**. Item usado de brechó é **peça física única**; esse modelo de feed não carrega esse estoque. (Fonte: so-zou.jp,解説 do VC API, lido 2026-11-30.)
- O único programa da **2nd STREET** achado no ValueCommerce é o de **買取 (recompra)**, não o catálogo da loja online. (Fonte: valuecommerce.ne.jp/client/fashion.html, lido 2026-11-30.)
- Nenhuma evidência de loja oficial das três redes espelhando o estoque usado em Rakuten/Yahoo!ショッピング — as referências de EC são sempre as lojas próprias (OFFモール, トレファクONLINE, セカンドストリート). (Buscas 2026-11-30.)
- **HARD OFF JAPAN no eBay** (loja oficial aberta em 2025-10-01) existe, mas é vitrine de exportação curada (guitarras primeiro), não o estoque do Off Mall. O robô já lê eBay. (Fonte: blog.onemall.jp, lido 2026-11-30.)
- Uso da API do VC exigiria cadastro de afiliado +提携 aprovada por programa "Webサービス対応" — candidatura com site no ar, não é gesto de uma noite.

## Ramos que restam (registrados, não explorados)
- API interna dos apps das lojas (engenharia reversa; dias de trabalho, zona cinzenta de termos).
- Jina **com chave** (rota A autenticada): o código do robô já aceita `JINA_API_KEY` e os workflows já repassam o segredo (2026-11-30); falta o gesto do Fabricio (conta grátis no jina.ai + segredo no GitHub) e a prova em produção.
- PC de casa (runner próprio) e proxy residencial: rotas de endereço, fora da G.
